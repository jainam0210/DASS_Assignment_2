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

    list_response = requests.get(f"{BASE_URL}/api/v1/orders", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200

    orders = _extract_orders_list(list_response.json())
    if not orders:
        pytest.skip("No orders available to test invoice")

    order_id = _extract_order_id(orders[0])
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

    subtotal = payload.get("subtotal")
    gst = payload.get("gst") or payload.get("gst_amount")
    total = payload.get("total")

    if not all(isinstance(x, (int, float)) for x in (subtotal, gst, total)):
        pytest.skip("Invoice payload did not expose subtotal/gst/total numeric fields")

    assert abs((float(subtotal) + float(gst)) - float(total)) < 1e-6
