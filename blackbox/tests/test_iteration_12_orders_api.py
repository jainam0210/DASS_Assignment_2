import pytest
import requests

import math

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


def _extract_orders_list(payload):
    return _extract_list(payload, keys=("orders",))


def _extract_order_id(order_obj):
    if not isinstance(order_obj, dict):
        return None
    for key in ("order_id", "id", "orderId"):
        value = order_obj.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _extract_status(order_obj):
    if not isinstance(order_obj, dict):
        return None
    for key in ("status", "order_status", "orderStatus"):
        value = order_obj.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().upper()
    return None


def _extract_products_list(payload):
    return _extract_list(payload, keys=("products",))


def _extract_product_id(prod_obj):
    if not isinstance(prod_obj, dict):
        return None
    pid = prod_obj.get("product_id", prod_obj.get("id"))
    if isinstance(pid, int) and pid > 0:
        return pid
    return None


def _extract_product_price(prod_obj):
    if not isinstance(prod_obj, dict):
        return None
    price = prod_obj.get("price")
    if isinstance(price, (int, float)) and price > 0:
        return float(price)
    return None


def _extract_product_stock(prod_obj):
    if not isinstance(prod_obj, dict):
        return None
    stock = prod_obj.get("stock", prod_obj.get("quantity"))
    if isinstance(stock, int):
        return stock
    return None


def _get_any_in_stock_active_product():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200
    products = _extract_products_list(response.json())
    if not products:
        pytest.skip("No products available to create an order")

    # Prefer higher priced products to reduce quantity needed.
    candidates = []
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
        candidates.append((pid, price, stock))

    if not candidates:
        pytest.skip("No in-stock active products available to create an order")
    candidates.sort(key=lambda t: t[1], reverse=True)
    return candidates[0]


def _admin_get_product_stock(product_id):
    resp = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert resp.status_code == 200
    products = _extract_products_list(resp.json())
    if not products:
        return None
    for prod in products:
        pid = _extract_product_id(prod)
        if pid == product_id:
            return _extract_product_stock(prod)
    return None


def _cart_clear(user_id):
    return requests.delete(f"{BASE_URL}/api/v1/cart/clear", headers=_user_headers(user_id), timeout=10)


def _cart_add(user_id, product_id, quantity):
    return requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"product_id": product_id, "quantity": quantity},
        timeout=10,
    )


def _checkout(user_id, payment_method):
    return requests.post(
        f"{BASE_URL}/api/v1/checkout",
        headers=_user_headers(user_id),
        json={"payment_method": payment_method},
        timeout=10,
    )


def _create_order_and_get_id(user_id):
    before_list = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert before_list.status_code == 200
    before_orders = _extract_orders_list(before_list.json())
    before_ids = {
        oid
        for oid in (_extract_order_id(o) for o in before_orders)
        if isinstance(oid, int)
    }

    # Create a minimal order via CARD (avoids wallet constraints).
    _cart_clear(user_id)
    pid, price, stock = _get_any_in_stock_active_product()
    qty = 1
    if isinstance(stock, int):
        qty = min(qty, stock)
    added = _cart_add(user_id, pid, qty)
    assert added.status_code in (200, 201)

    checkout_resp = _checkout(user_id, "CARD")
    assert checkout_resp.status_code == 200

    # Re-fetch orders to confirm creation.
    after_list = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert after_list.status_code == 200
    after_orders = _extract_orders_list(after_list.json())
    assert after_orders, "Checkout succeeded but no order appears in orders list"

    # Identify the new order by set difference; fall back to max order_id.
    after_ids = [oid for oid in (_extract_order_id(o) for o in after_orders) if isinstance(oid, int)]
    new_ids = [oid for oid in after_ids if oid not in before_ids]
    if new_ids:
        return max(new_ids)
    return max(after_ids)


def _create_order_for_product_and_get_id(user_id, product_id, quantity):
    before_list = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert before_list.status_code == 200
    before_orders = _extract_orders_list(before_list.json())
    before_ids = {
        oid
        for oid in (_extract_order_id(o) for o in before_orders)
        if isinstance(oid, int)
    }

    _cart_clear(user_id)
    added = _cart_add(user_id, product_id, quantity)
    assert added.status_code in (200, 201)

    checkout_resp = _checkout(user_id, "CARD")
    assert checkout_resp.status_code == 200

    after_list = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert after_list.status_code == 200
    after_orders = _extract_orders_list(after_list.json())
    assert after_orders, "Checkout succeeded but no order appears in orders list"

    after_ids = [oid for oid in (_extract_order_id(o) for o in after_orders) if isinstance(oid, int)]
    new_ids = [oid for oid in after_ids if oid not in before_ids]
    if new_ids:
        return max(new_ids)
    return max(after_ids)


def _ensure_at_least_one_order_exists(user_id):
    list_response = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200
    orders = _extract_orders_list(list_response.json())
    if orders:
        return _extract_order_id(orders[0])

    return _create_order_and_get_id(user_id)


def _extract_invoice_numbers(payload):
    if not isinstance(payload, dict):
        return None

    subtotal = payload.get("subtotal", payload.get("sub_total"))
    gst = payload.get("gst")
    if gst is None:
        gst = payload.get("gst_amount", payload.get("tax"))
    total = payload.get("total")
    if total is None:
        total = payload.get("total_amount", payload.get("grand_total"))

    if all(isinstance(x, (int, float)) for x in (subtotal, gst, total)):
        return float(subtotal), float(gst), float(total)
    return None


def test_orders_list_valid_returns_200_and_collection():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), (list, dict))


def test_orders_list_missing_user_header_returns_400():
    response = requests.get(f"{BASE_URL}/api/v1/orders", headers=_admin_headers(), timeout=10)

    assert response.status_code == 400


def test_orders_detail_existing_order_returns_200_when_any_order_exists():
    user_id = _get_existing_user_id()

    list_response = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200

    orders = _extract_orders_list(list_response.json())
    if not orders:
        pytest.skip("No existing orders available to test detail endpoint")

    order_id = _extract_order_id(orders[0])
    if order_id is None:
        pytest.skip("Could not infer order_id from orders list payload")

    response = requests.get(f"{BASE_URL}/api/v1/orders/{order_id}", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_orders_detail_non_existent_returns_404():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/orders/2147483647", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 404


def test_orders_cancel_non_existent_returns_404():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/orders/2147483647/cancel",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 404


def test_orders_cancel_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()
    order_id = _ensure_at_least_one_order_exists(user_id)

    response = requests.post(
        f"{BASE_URL}/api/v1/orders/{order_id}/cancel",
        headers={"X-User-ID": str(user_id)},
        json={},
        timeout=10,
    )

    assert response.status_code == 401


def test_orders_cancel_delivered_rejected_when_delivered_order_exists():
    user_id = _get_existing_user_id()

    list_response = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200

    orders = _extract_orders_list(list_response.json())
    if not orders:
        pytest.skip("No orders available")

    delivered_id = None
    for order in orders:
        if _extract_status(order) == "DELIVERED":
            delivered_id = _extract_order_id(order)
            break

    if delivered_id is None:
        pytest.skip("No delivered order available to test cancel rejection")

    response = requests.post(
        f"{BASE_URL}/api/v1/orders/{delivered_id}/cancel",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_orders_invoice_existing_order_returns_200_and_totals_are_consistent_when_fields_present():
    user_id = _get_existing_user_id()

    ensured_order_id = _ensure_at_least_one_order_exists(user_id)

    list_response = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200

    orders = _extract_orders_list(list_response.json())
    if not orders:
        pytest.skip("No orders available to test invoice")

    order_id = ensured_order_id or _extract_order_id(orders[0])
    if order_id is None:
        pytest.skip("Could not infer order_id")

    response = requests.get(
        f"{BASE_URL}/api/v1/orders/{order_id}/invoice",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)

    extracted = _extract_invoice_numbers(payload)
    assert extracted is not None, f"Invoice payload missing numeric subtotal/gst/total fields: {payload}"
    subtotal, gst, total = extracted

    # Totals must be consistent.
    assert abs((subtotal + gst) - total) < 1e-6

    # Spec: GST is 5% and added only once.
    expected_gst = subtotal * 0.05
    assert gst == pytest.approx(expected_gst, abs=0.01)


def test_orders_invoice_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()
    order_id = _ensure_at_least_one_order_exists(user_id)

    response = requests.get(
        f"{BASE_URL}/api/v1/orders/{order_id}/invoice",
        headers={"X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 401


@pytest.mark.parametrize("bad_id", ["abc", "1.5", "-1", "0"])
def test_orders_detail_bad_id_format_rejected(bad_id):
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/orders/{bad_id}",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_orders_cancel_non_delivered_order_succeeds_when_possible():
    user_id = _get_existing_user_id()

    order_id = _create_order_and_get_id(user_id)
    response = requests.post(
        f"{BASE_URL}/api/v1/orders/{order_id}/cancel",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    # Some implementations may return 200 or 204.
    assert response.status_code in (200, 204)


def test_orders_cancel_restores_stock_exactly_when_stock_field_available():
    user_id = _get_existing_user_id()

    pid, _price, stock_before = _get_any_in_stock_active_product()
    if stock_before is None:
        pytest.skip("Stock not available; cannot validate stock restoration")
    if stock_before < 1:
        pytest.skip("Insufficient stock")

    order_id = _create_order_for_product_and_get_id(user_id, pid, 1)

    stock_after_checkout = _admin_get_product_stock(pid)
    if stock_after_checkout is None:
        pytest.skip("Could not re-read stock after checkout")

    assert stock_after_checkout == stock_before - 1

    cancel_resp = requests.post(
        f"{BASE_URL}/api/v1/orders/{order_id}/cancel",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )
    assert cancel_resp.status_code in (200, 204)

    stock_after_cancel = _admin_get_product_stock(pid)
    if stock_after_cancel is None:
        pytest.skip("Could not re-read stock after cancel")

    assert stock_after_cancel == stock_before
