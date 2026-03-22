import requests

BASE_URL = "http://localhost:8080"


def _admin_headers(roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number)}


def _extract_orders_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("orders", "data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_products_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("products", "data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_id(obj, keys):
    if not isinstance(obj, dict):
        return None
    for key in keys:
        value = obj.get(key)
        if isinstance(value, int):
            return value
    return None


def _extract_numeric(obj, keys):
    if not isinstance(obj, dict):
        return None
    for key in keys:
        value = obj.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    return None


def test_admin_orders_valid_request_returns_200_and_collection():
    response = requests.get(f"{BASE_URL}/api/v1/admin/orders", headers=_admin_headers(), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    orders = _extract_orders_list(payload)
    assert isinstance(payload, (list, dict))
    assert isinstance(orders, list)


def test_admin_orders_valid_without_x_user_id_header():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/orders",
        headers={"X-Roll-Number": "2024101057"},
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_orders_missing_roll_header_returns_401():
    response = requests.get(f"{BASE_URL}/api/v1/admin/orders", timeout=10)

    assert response.status_code == 401


def test_admin_orders_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/orders",
        headers={"X-Roll-Number": "bad-roll"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_orders_roll_header_boundary_high_int_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/orders",
        headers=_admin_headers(2147483647),
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_orders_invalid_path_parameter_type_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/orders/abc",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_orders_invalid_id_path_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/orders/1",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_orders_extra_x_user_id_header_ignored_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/orders",
        headers={"X-Roll-Number": "2024101057", "X-User-ID": "1"},
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_products_valid_request_returns_200_and_collection():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    products = _extract_products_list(payload)
    assert isinstance(payload, (list, dict))
    assert isinstance(products, list)


def test_admin_products_missing_roll_header_returns_401():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", timeout=10)

    assert response.status_code == 401


def test_admin_products_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/products",
        headers={"X-Roll-Number": "not-valid"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_products_valid_without_x_user_id_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/products",
        headers={"X-Roll-Number": "2024101057"},
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_products_roll_header_boundary_high_int_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/products",
        headers=_admin_headers(2147483647),
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_products_id_boundary_high_value_non_existent_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/products/2147483647",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_products_id_boundary_non_positive_returns_client_error():
    for invalid_product_id in (0, -1):
        response = requests.get(
            f"{BASE_URL}/api/v1/admin/products/{invalid_product_id}",
            headers=_admin_headers(),
            timeout=10,
        )
        assert response.status_code in (400, 404)


def test_admin_products_invalid_path_parameter_type_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/products/abc",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_products_ids_positive_and_unique_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    products = _extract_products_list(response.json())
    if not products:
        return

    ids = [pid for pid in (_extract_id(p, keys=("product_id", "id", "productId")) for p in products) if isinstance(pid, int)]
    if not ids:
        return

    assert all(pid > 0 for pid in ids)
    assert len(ids) == len(set(ids))


def test_admin_products_price_positive_and_stock_non_negative_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    products = _extract_products_list(response.json())
    if not products:
        return

    checked = 0
    for prod in products[:50]:
        price = _extract_numeric(prod, keys=("price", "unit_price", "unitPrice"))
        stock = _extract_id(prod, keys=("stock", "quantity", "available_stock", "available"))

        if price is not None:
            assert price > 0
            checked += 1
        if isinstance(stock, int):
            assert stock >= 0
            checked += 1

    if checked == 0:
        return


def test_admin_orders_ids_positive_and_unique_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/orders", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    orders = _extract_orders_list(response.json())
    if not orders:
        return

    ids = [oid for oid in (_extract_id(o, keys=("order_id", "id", "orderId")) for o in orders) if isinstance(oid, int)]
    if not ids:
        return

    assert all(oid > 0 for oid in ids)
    assert len(ids) == len(set(ids))


def test_admin_orders_totals_consistent_when_fields_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/orders", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200
    orders = _extract_orders_list(response.json())
    if not orders:
        return

    any_checked = False
    for order in orders[:25]:
        subtotal = _extract_numeric(order, keys=("subtotal", "sub_total", "subTotal"))
        gst = _extract_numeric(order, keys=("gst", "gst_amount", "tax"))
        total = _extract_numeric(order, keys=("total", "total_amount", "grand_total", "grandTotal"))
        if subtotal is None or gst is None or total is None:
            continue
        any_checked = True
        assert abs((subtotal + gst) - total) < 1e-6

    if not any_checked:
        return