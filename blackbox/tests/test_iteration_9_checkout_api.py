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


def _extract_product_id(product_obj):
    if not isinstance(product_obj, dict):
        return None
    for key in ("product_id", "id", "productId"):
        value = product_obj.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _extract_stock(product_obj):
    if not isinstance(product_obj, dict):
        return None
    for key in ("stock", "quantity", "available_stock"):
        value = product_obj.get(key)
        if isinstance(value, int):
            return value
    return None


def _extract_price(product_obj):
    if not isinstance(product_obj, dict):
        return None
    for key in ("price", "unit_price", "unitPrice"):
        value = product_obj.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    return None


def _is_active(product_obj):
    if not isinstance(product_obj, dict):
        return True
    for key in ("is_active", "active"):
        value = product_obj.get(key)
        if isinstance(value, bool):
            return value
    status = product_obj.get("status")
    if isinstance(status, str):
        normalized = status.strip().lower()
        if normalized in ("active", "inactive"):
            return normalized == "active"
    return True


def _cart_clear(user_id):
    return requests.delete(f"{BASE_URL}/api/v1/cart/clear", headers=_user_headers(user_id), timeout=10)


def _cart_add(user_id, product_id, quantity):
    return requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"product_id": product_id, "quantity": quantity},
        timeout=10,
    )


def _select_product_for_cart(min_total=None):
    resp = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert resp.status_code == 200
    products = _extract_list(resp.json(), keys=("products",))
    if not products:
        pytest.fail("No products in admin payload")

    for prod in products:
        if not _is_active(prod):
            continue
        pid = _extract_product_id(prod)
        stock = _extract_stock(prod)
        price = _extract_price(prod)
        if pid is None:
            continue
        if stock is not None and stock <= 0:
            continue
        if min_total is not None and price is not None and stock is not None:
            # try to meet min_total with available stock
            max_total = price * stock
            if max_total >= min_total:
                qty = int(min(stock, max(1, (min_total + price - 1) // price)))
                return pid, qty
        # fallback
        return pid, 1

    pytest.fail("No suitable product found")


def _extract_payment_status(payload):
    if not isinstance(payload, dict):
        return None
    value = payload.get("payment_status") or payload.get("paymentStatus")
    if isinstance(value, str) and value.strip():
        return value.strip().upper()
    return None


def _select_product_for_cart_with_max_total(max_total):
    resp = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert resp.status_code == 200
    products = _extract_list(resp.json(), keys=("products",))
    if not products:
        pytest.fail("No products in admin payload")

    for prod in products:
        if not _is_active(prod):
            continue
        pid = _extract_product_id(prod)
        stock = _extract_stock(prod)
        price = _extract_price(prod)
        if pid is None or price is None:
            continue
        if isinstance(stock, int) and stock < 1:
            continue
        if price <= max_total:
            return pid, 1

    pytest.fail("Could not find a product with price <= max_total")


def _wallet_get_balance(user_id):
    resp = requests.get(f"{BASE_URL}/api/v1/wallet", headers=_user_headers(user_id), timeout=10)
    assert resp.status_code == 200
    payload = resp.json()
    if isinstance(payload, dict):
        for key in ("balance", "wallet_balance", "walletBalance"):
            value = payload.get(key)
            if isinstance(value, (int, float)):
                return float(value)
        nested = payload.get("wallet")
        if isinstance(nested, dict):
            value = nested.get("balance")
            if isinstance(value, (int, float)):
                return float(value)
    pytest.fail("Could not infer wallet balance from /wallet payload")


def _wallet_add(user_id, amount):
    return requests.post(
        f"{BASE_URL}/api/v1/wallet/add",
        headers=_user_headers(user_id),
        json={"amount": amount},
        timeout=10,
    )


def _ensure_wallet_balance_at_least(user_id, minimum_balance):
    current = _wallet_get_balance(user_id)
    if current >= minimum_balance:
        return
    needed = minimum_balance - current
    resp = _wallet_add(user_id, int(needed) + 1)
    assert resp.status_code == 200


def _checkout(user_id, payment_method):
    return requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers=_user_headers(user_id),
        json={"payment_method": payment_method},
        timeout=10,
    )


def test_checkout_missing_user_header_returns_400():
    response = requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers=_admin_headers(),
        json={"payment_method": "CARD"},
        timeout=10,
    )

    assert response.status_code == 400


def test_checkout_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers={"X-User-ID": str(user_id)},
        json={"payment_method": "CARD"},
        timeout=10,
    )

    assert response.status_code == 401


def test_checkout_invalid_payment_method_rejected():
    user_id = _get_existing_user_id()

    response = _checkout(user_id, "PAYPAL")

    assert response.status_code == 400


def test_checkout_missing_payment_method_rejected():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_checkout_payment_method_wrong_type_rejected():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers=_user_headers(user_id),
        json={"payment_method": 123},
        timeout=10,
    )

    assert response.status_code == 400


def test_checkout_empty_cart_rejected():
    user_id = _get_existing_user_id()

    _cart_clear(user_id)
    response = _checkout(user_id, "CARD")

    assert response.status_code == 400


def test_checkout_card_non_empty_cart_succeeds_and_paid_status_when_available():
    user_id = _get_existing_user_id()

    _cart_clear(user_id)
    pid, qty = _select_product_for_cart()
    added = _cart_add(user_id, pid, qty)
    assert added.status_code in (200, 201)

    response = _checkout(user_id, "CARD")

    assert response.status_code == 200

    payload = response.json()
    if isinstance(payload, dict):
        status = payload.get("payment_status") or payload.get("paymentStatus")
        if isinstance(status, str):
            assert status.upper() == "PAID"


def test_checkout_cod_non_empty_cart_below_threshold_succeeds_and_pending_status_when_possible():
    user_id = _get_existing_user_id()

    _cart_clear(user_id)
    pid, qty = _select_product_for_cart_with_max_total(max_total=5000)
    added = _cart_add(user_id, pid, qty)
    assert added.status_code in (200, 201)

    response = _checkout(user_id, "COD")
    assert response.status_code == 200

    status = _extract_payment_status(response.json())
    if status is not None:
        assert status == "PENDING"


def test_checkout_wallet_non_empty_cart_sets_pending_status_when_checkout_succeeds():
    user_id = _get_existing_user_id()

    # Make this deterministic even if the implementation tries to immediately validate/deduct wallet funds.
    _ensure_wallet_balance_at_least(user_id, 100.0)

    _cart_clear(user_id)
    pid, qty = _select_product_for_cart()
    added = _cart_add(user_id, pid, qty)
    assert added.status_code in (200, 201)

    response = _checkout(user_id, "WALLET")
    assert response.status_code == 200

    status = _extract_payment_status(response.json())
    if status is not None:
        assert status == "PENDING"


def test_checkout_success_clears_cart_empty_cart_rejected_afterwards_when_possible():
    user_id = _get_existing_user_id()

    _cart_clear(user_id)
    pid, qty = _select_product_for_cart()
    added = _cart_add(user_id, pid, qty)
    assert added.status_code in (200, 201)

    response = _checkout(user_id, "CARD")
    assert response.status_code == 200

    # After successful checkout, cart should be empty, and a second checkout should be rejected.
    response2 = _checkout(user_id, "CARD")
    assert response2.status_code == 400


def test_checkout_cod_total_above_5000_rejected_when_possible_to_construct():
    user_id = _get_existing_user_id()

    _cart_clear(user_id)
    pid, qty = _select_product_for_cart(min_total=5001)
    added = _cart_add(user_id, pid, qty)
    assert added.status_code in (200, 201)

    response = _checkout(user_id, "COD")

    assert response.status_code == 400


def test_checkout_missing_json_body_rejected_with_400():
    user_id = _get_existing_user_id()
    response = requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers=_user_headers(user_id),
        timeout=10,
    )
    assert response.status_code == 400


def test_checkout_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()
    response = requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers={"X-Roll-Number": "bad-roll", "X-User-ID": str(user_id)},
        json={"payment_method": "CARD"},
        timeout=10,
    )
    assert response.status_code == 400


def test_checkout_totals_gst_consistent_when_fields_present():
    user_id = _get_existing_user_id()

    _cart_clear(user_id)
    pid, qty = _select_product_for_cart()
    added = _cart_add(user_id, pid, qty)
    assert added.status_code in (200, 201)

    response = _checkout(user_id, "CARD")
    assert response.status_code == 200

    payload = response.json()
    if not isinstance(payload, dict):
        return

    subtotal = payload.get("subtotal")
    gst = payload.get("gst")
    total = payload.get("total")
    if not (isinstance(subtotal, (int, float)) and isinstance(gst, (int, float)) and isinstance(total, (int, float))):
        return

    assert float(total) == pytest.approx(float(subtotal) + float(gst), abs=0.01)
    assert float(gst) == pytest.approx(float(subtotal) * 0.05, abs=0.01)
