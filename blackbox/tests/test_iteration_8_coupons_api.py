from datetime import datetime, timezone
import uuid
import math

import pytest
import requests

BASE_URL = "http://localhost:8080"


def _admin_headers(roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number)}


def _user_headers(user_id, roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number), "X-User-ID": str(user_id)}


def _extract_list(payload, keys):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in keys:
            value = payload.get(key)
            if isinstance(value, list):
                return value
        for key in ("data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_users_list(payload):
    return _extract_list(payload, keys=("users",))


def _extract_user_id(user_obj):
    if not isinstance(user_obj, dict):
        return None
    for key in ("user_id", "id", "userId"):
        value = user_obj.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _get_existing_user_id():
    response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    users = _extract_users_list(response.json())
    if not users:
        pytest.fail("No users available to test user-scoped endpoints")

    user_id = _extract_user_id(users[0])
    if user_id is None:
        pytest.fail("Could not infer user_id from admin users payload")

    return user_id


def _extract_coupon_code(coupon_obj):
    if not isinstance(coupon_obj, dict):
        return None
    for key in ("code", "coupon_code", "couponCode"):
        value = coupon_obj.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _parse_datetime_maybe(value):
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    for fmt in (
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ):
        try:
            dt = datetime.strptime(value, fmt)
            # Treat parsed datetimes as UTC for comparisons.
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def _is_expired(coupon_obj):
    if not isinstance(coupon_obj, dict):
        return None
    for key in ("expires_at", "expiry", "expiresOn", "expiry_date"):
        dt = _parse_datetime_maybe(coupon_obj.get(key))
        if dt is not None:
            return dt < datetime.now(timezone.utc)
    # Some APIs expose an explicit boolean.
    value = coupon_obj.get("is_expired")
    if isinstance(value, bool):
        return value
    return None


def _get_non_expired_active_coupons():
    coupons = _get_any_coupon_from_admin()
    now = datetime.now(timezone.utc)
    candidates = []
    for c in coupons:
        if not isinstance(c, dict):
            continue
        if c.get("is_active") is False:
            continue
        expiry = _parse_datetime_maybe(c.get("expiry_date"))
        if expiry is not None and expiry <= now:
            continue
        # If expiry is missing/unknown, still allow it but it may fail later.
        candidates.append(c)
    return candidates


def _get_coupon_min_cart_value(coupon_obj):
    if not isinstance(coupon_obj, dict):
        return None
    value = coupon_obj.get("min_cart_value")
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _extract_product_price(prod_obj):
    if not isinstance(prod_obj, dict):
        return None
    value = prod_obj.get("price")
    if isinstance(value, (int, float)) and value > 0:
        return float(value)
    return None


def _extract_product_stock(prod_obj):
    if not isinstance(prod_obj, dict):
        return None
    value = prod_obj.get("stock", prod_obj.get("quantity"))
    if isinstance(value, int):
        return value
    return None


def _extract_product_id(prod_obj):
    if not isinstance(prod_obj, dict):
        return None
    pid = prod_obj.get("product_id", prod_obj.get("id"))
    if isinstance(pid, int) and pid > 0:
        return pid
    return None


def _get_products_for_cart_building():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200
    products = _extract_list(response.json(), keys=("products",))
    if not products:
        pytest.fail("No products available to build a cart")

    out = []
    for prod in products:
        if not isinstance(prod, dict):
            continue
        active = prod.get("is_active", prod.get("active"))
        if isinstance(active, bool) and not active:
            continue
        pid = _extract_product_id(prod)
        price = _extract_product_price(prod)
        stock = _extract_product_stock(prod)
        if pid is None or price is None:
            continue
        if isinstance(stock, int) and stock < 1:
            continue
        out.append((pid, price, stock))

    if not out:
        pytest.fail("No in-stock active products with price found")
    # Prefer higher priced items so we can reach min_cart_value with fewer adds.
    out.sort(key=lambda t: t[1], reverse=True)
    return out


def _cart_add(user_id, product_id, quantity):
    return requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"product_id": product_id, "quantity": quantity},
        timeout=10,
    )


def _build_cart_to_reach_subtotal_at_least(user_id, target_subtotal):
    if target_subtotal is None or target_subtotal <= 0:
        pytest.fail("Invalid target subtotal for cart build")

    products = _get_products_for_cart_building()
    _cart_clear(user_id)

    built_subtotal = 0.0
    for pid, price, stock in products:
        if built_subtotal >= target_subtotal:
            break
        remaining = target_subtotal - built_subtotal
        qty = max(1, int(math.ceil(remaining / price)))
        if isinstance(stock, int):
            qty = min(qty, stock)
        if qty < 1:
            continue
        resp = _cart_add(user_id, pid, qty)
        assert resp.status_code in (200, 201)
        built_subtotal += float(qty) * float(price)

    if built_subtotal < target_subtotal:
        pytest.fail("Unable to build a cart meeting min_cart_value with available stock")

    return built_subtotal


def _compute_expected_discount(subtotal, discount_type, discount_value, max_discount):
    if discount_type == "FIXED":
        discount = float(discount_value)
    elif discount_type == "PERCENT":
        discount = float(subtotal) * float(discount_value) / 100.0
    else:
        pytest.fail(f"Unknown discount_type: {discount_type!r}")

    if isinstance(max_discount, (int, float)):
        discount = min(discount, float(max_discount))
    # Discount should never exceed subtotal.
    discount = min(discount, float(subtotal))
    return discount


def _get_any_coupon_from_admin():
    response = requests.get(f"{BASE_URL}/api/v1/admin/coupons", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    coupons = _extract_list(response.json(), keys=("coupons",))
    if not coupons:
        pytest.fail("No coupons available in admin view")

    return coupons


def _select_coupon(predicate):
    coupons = _get_any_coupon_from_admin()
    for coupon in coupons:
        if predicate(coupon):
            code = _extract_coupon_code(coupon)
            if code:
                return code, coupon
    pytest.fail("No coupon matched the required criteria for this test")


def _get_in_stock_active_product_id():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    products = _extract_list(response.json(), keys=("products",))
    if not products:
        pytest.fail("No products available to build a cart")

    for prod in products:
        if isinstance(prod, dict):
            active = prod.get("is_active", prod.get("active"))
            if isinstance(active, bool) and not active:
                continue
            pid = prod.get("product_id", prod.get("id"))
            stock = prod.get("stock", prod.get("quantity"))
            if isinstance(pid, int) and pid > 0:
                if isinstance(stock, int):
                    if stock > 0:
                        return pid
                else:
                    return pid

    pytest.fail("No suitable product found for cart setup")


def _cart_clear(user_id):
    return requests.delete(f"{BASE_URL}/api/v1/cart/clear", headers=_user_headers(user_id), timeout=10)


def _cart_add_one_item(user_id):
    product_id = _get_in_stock_active_product_id()
    _cart_clear(user_id)
    response = requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"product_id": product_id, "quantity": 1},
        timeout=10,
    )
    assert response.status_code in (200, 201)
    return product_id


def test_coupon_apply_missing_user_header_returns_400():
    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_admin_headers(),
        json={"coupon_code": "ANY"},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers={"X-User-ID": str(user_id)},
        json={"coupon_code": "ANY"},
        timeout=10,
    )

    assert response.status_code == 401


def test_coupon_apply_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers={"X-Roll-Number": "bad-roll", "X-User-ID": str(user_id)},
        json={"coupon_code": "ANY"},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_missing_coupon_code_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_wrong_types_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": 12345},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_missing_json_body_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_empty_coupon_code_rejected_with_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": ""},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_unknown_coupon_code_rejected_with_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": f"ZZZ-{uuid.uuid4().hex[:12]}"},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_remove_missing_user_header_returns_400():
    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/remove",
        headers=_admin_headers(),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_remove_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/remove",
        headers={"X-User-ID": str(user_id)},
        json={},
        timeout=10,
    )

    assert response.status_code == 401


def test_coupon_remove_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/remove",
        headers={"X-Roll-Number": "not-an-int", "X-User-ID": str(user_id)},
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_expired_coupon_rejected_when_expired_coupon_available():
    user_id = _get_existing_user_id()
    _cart_add_one_item(user_id)

    coupons = _get_any_coupon_from_admin()
    expired = [c for c in coupons if _is_expired(c) is True]
    if not expired:
        # No expired coupons exposed by the admin endpoint; that itself is acceptable.
        assert all(_is_expired(c) is not True for c in coupons)
        return

    coupon_obj = expired[0]
    code = _extract_coupon_code(coupon_obj)
    assert code

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": code},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_then_remove_succeeds_when_valid_coupon_available():
    user_id = _get_existing_user_id()
    coupons = _get_non_expired_active_coupons()
    assert coupons, "No active, non-expired coupons available"

    # Choose the easiest-to-apply coupon (smallest min_cart_value).
    coupons_with_min = [c for c in coupons if _get_coupon_min_cart_value(c) is not None]
    assert coupons_with_min, "No coupon exposed min_cart_value; cannot deterministically build eligible cart"
    coupon_obj = min(coupons_with_min, key=lambda c: _get_coupon_min_cart_value(c))
    code = _extract_coupon_code(coupon_obj)
    assert code

    min_cart_value = _get_coupon_min_cart_value(coupon_obj)
    assert min_cart_value is not None
    _build_cart_to_reach_subtotal_at_least(user_id, min_cart_value)

    apply_resp = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": code},
        timeout=10,
    )

    assert apply_resp.status_code == 200

    remove_resp = requests.post(
        f"{BASE_URL}/api/v1/coupon/remove",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert remove_resp.status_code in (200, 204)


def test_coupon_discount_calculation_matches_spec_for_available_coupon_types():
    user_id = _get_existing_user_id()
    coupons = _get_non_expired_active_coupons()
    assert coupons, "No active, non-expired coupons available"

    tested_any = False
    for discount_type in ("FIXED", "PERCENT"):
        typed = [c for c in coupons if isinstance(c, dict) and c.get("discount_type") == discount_type]
        if not typed:
            continue

        coupons_with_min = [c for c in typed if _get_coupon_min_cart_value(c) is not None]
        assert coupons_with_min, "No coupon exposed min_cart_value; cannot deterministically build eligible cart"

        coupon_obj = min(coupons_with_min, key=lambda c: _get_coupon_min_cart_value(c))
        code = _extract_coupon_code(coupon_obj)
        assert code

        min_cart_value = _get_coupon_min_cart_value(coupon_obj)
        subtotal = _build_cart_to_reach_subtotal_at_least(user_id, min_cart_value)

        apply_resp = requests.post(
            f"{BASE_URL}/api/v1/coupon/apply",
            headers=_user_headers(user_id),
            json={"coupon_code": code},
            timeout=10,
        )
        assert apply_resp.status_code == 200

        payload = apply_resp.json()
        assert isinstance(payload, dict)
        assert "discount" in payload
        assert "new_total" in payload

        expected_discount = _compute_expected_discount(
            subtotal=subtotal,
            discount_type=coupon_obj.get("discount_type"),
            discount_value=coupon_obj.get("discount_value"),
            max_discount=coupon_obj.get("max_discount"),
        )
        expected_new_total = float(subtotal) - float(expected_discount)

        assert float(payload["discount"]) == pytest.approx(float(expected_discount), abs=0.01)
        assert float(payload["new_total"]) == pytest.approx(float(expected_new_total), abs=0.01)

        remove_resp = requests.post(
            f"{BASE_URL}/api/v1/coupon/remove",
            headers=_user_headers(user_id),
            json={},
            timeout=10,
        )
        assert remove_resp.status_code in (200, 204)
        tested_any = True

    assert tested_any, "No coupons with recognized discount_type (FIXED/PERCENT) were available to validate"


def test_coupon_min_cart_value_enforced_for_non_expired_coupon():
    user_id = _get_existing_user_id()
    coupons = [c for c in _get_non_expired_active_coupons() if _get_coupon_min_cart_value(c) is not None]
    assert coupons, "No active, non-expired coupons with min_cart_value available"

    coupon_obj = max(coupons, key=lambda c: _get_coupon_min_cart_value(c))
    code = _extract_coupon_code(coupon_obj)
    assert code

    min_cart_value = _get_coupon_min_cart_value(coupon_obj)
    assert min_cart_value is not None

    # Build a cart deliberately BELOW the min cart value (empty cart should always be below).
    _cart_clear(user_id)
    resp = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": code},
        timeout=10,
    )
    assert resp.status_code == 400


def test_admin_coupons_expose_non_empty_list():
    coupons = _get_any_coupon_from_admin()
    assert isinstance(coupons, list)
    assert coupons, "Admin coupons list was empty"


def test_admin_coupon_discount_type_known_when_present():
    coupons = _get_any_coupon_from_admin()
    # Enforce that any exposed discount_type follows the spec's two-type model.
    for c in coupons:
        if not isinstance(c, dict):
            continue
        dt = c.get("discount_type")
        if dt is None:
            continue
        assert dt in ("FIXED", "PERCENT")


def test_coupon_apply_on_empty_cart_rejected_for_coupon_with_min_cart_value():
    user_id = _get_existing_user_id()
    coupons = [c for c in _get_non_expired_active_coupons() if _get_coupon_min_cart_value(c) is not None]
    assert coupons, "No active, non-expired coupons with min_cart_value available"

    coupon_obj = min(coupons, key=lambda c: _get_coupon_min_cart_value(c))
    code = _extract_coupon_code(coupon_obj)
    assert code

    _cart_clear(user_id)
    resp = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": code},
        timeout=10,
    )
    assert resp.status_code == 400
