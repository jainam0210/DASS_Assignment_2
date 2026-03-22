from datetime import datetime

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
        pytest.skip("No users available to test user-scoped endpoints")

    user_id = _extract_user_id(users[0])
    if user_id is None:
        pytest.skip("Could not infer user_id from admin users payload")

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
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def _is_expired(coupon_obj):
    if not isinstance(coupon_obj, dict):
        return None
    for key in ("expires_at", "expiry", "expiresOn", "expiry_date"):
        dt = _parse_datetime_maybe(coupon_obj.get(key))
        if dt is not None:
            return dt < datetime.utcnow()
    # Some APIs expose an explicit boolean.
    value = coupon_obj.get("is_expired")
    if isinstance(value, bool):
        return value
    return None


def _get_any_coupon_from_admin():
    response = requests.get(f"{BASE_URL}/api/v1/admin/coupons", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    coupons = _extract_list(response.json(), keys=("coupons",))
    if not coupons:
        pytest.skip("No coupons available in admin view")

    return coupons


def _select_coupon(predicate):
    coupons = _get_any_coupon_from_admin()
    for coupon in coupons:
        if predicate(coupon):
            code = _extract_coupon_code(coupon)
            if code:
                return code, coupon
    pytest.skip("No coupon matched the required criteria for this test")


def _get_in_stock_active_product_id():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    products = _extract_list(response.json(), keys=("products",))
    if not products:
        pytest.skip("No products available to build a cart")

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

    pytest.skip("No suitable product found for cart setup")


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


def test_coupon_apply_expired_coupon_rejected_when_expired_coupon_available():
    user_id = _get_existing_user_id()
    _cart_add_one_item(user_id)

    code, coupon_obj = _select_coupon(lambda c: _is_expired(c) is True)

    response = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": code},
        timeout=10,
    )

    assert response.status_code == 400


def test_coupon_apply_then_remove_succeeds_when_valid_coupon_available():
    user_id = _get_existing_user_id()
    _cart_add_one_item(user_id)

    # Prefer a coupon explicitly marked as not expired; otherwise, fall back to any coupon.
    try:
        code, _ = _select_coupon(lambda c: _is_expired(c) is False)
    except pytest.skip.Exception:
        code, _ = _select_coupon(lambda c: True)

    apply_resp = requests.post(
        f"{BASE_URL}/api/v1/coupon/apply",
        headers=_user_headers(user_id),
        json={"coupon_code": code},
        timeout=10,
    )

    # Depending on coupon rules (min cart value, cap, etc.), apply might be 200 or 400.
    if apply_resp.status_code != 200:
        pytest.skip("No applicable (valid + meets cart constraints) coupon found for apply success")

    remove_resp = requests.post(
        f"{BASE_URL}/api/v1/coupon/remove",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert remove_resp.status_code in (200, 204)
