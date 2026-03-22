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
    for key in ("stock", "quantity", "available_stock", "available"):
        value = product_obj.get(key)
        if isinstance(value, int):
            return value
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


def _get_in_stock_active_product():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    products = _extract_list(response.json(), keys=("products",))
    if not products:
        pytest.fail("No products returned by admin; cannot select product for cart tests")

    for prod in products:
        if not _is_active(prod):
            continue
        stock = _extract_stock(prod)
        product_id = _extract_product_id(prod)
        if product_id is None:
            continue
        if stock is None:
            # If stock isn't available in payload, we can still try to add quantity=1.
            return product_id, None
        if stock > 0:
            return product_id, stock

    pytest.fail("No active in-stock product found in admin payload")


def _get_active_product_with_stock_at_least(min_stock):
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200
    products = _extract_list(response.json(), keys=("products",))
    for prod in products:
        if not _is_active(prod):
            continue
        pid = _extract_product_id(prod)
        stock = _extract_stock(prod)
        if pid is None or stock is None:
            continue
        if stock >= min_stock:
            return pid, stock
    return None


def _get_two_distinct_active_products():
    response = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200
    products = _extract_list(response.json(), keys=("products",))
    if not products:
        pytest.fail("No products returned by admin")

    selected = []
    for prod in products:
        if not _is_active(prod):
            continue
        pid = _extract_product_id(prod)
        stock = _extract_stock(prod)
        if pid is None:
            continue
        if isinstance(stock, int) and stock < 1:
            continue
        selected.append((pid, stock))
        if len(selected) >= 2:
            break

    if len(selected) < 2:
        pytest.fail("Not enough distinct active products found")
    return selected[0], selected[1]


def _extract_item_product_id(item_obj):
    if not isinstance(item_obj, dict):
        return None
    for key in ("product_id", "productId", "id"):
        value = item_obj.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _extract_item_quantity(item_obj):
    if not isinstance(item_obj, dict):
        return None
    value = item_obj.get("quantity")
    if isinstance(value, int):
        return value
    return None


def _cart_get(user_id):
    return requests.get(f"{BASE_URL}/api/v1/cart", headers=_user_headers(user_id), timeout=10)


def _cart_add(user_id, product_id, quantity):
    return requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"product_id": product_id, "quantity": quantity},
        timeout=10,
    )


def _cart_update(user_id, product_id, quantity):
    return requests.post(
        f"{BASE_URL}/api/v1/cart/update",
        headers=_user_headers(user_id),
        json={"product_id": product_id, "quantity": quantity},
        timeout=10,
    )


def _cart_remove(user_id, product_id):
    return requests.post(
        f"{BASE_URL}/api/v1/cart/remove",
        headers=_user_headers(user_id),
        json={"product_id": product_id},
        timeout=10,
    )


def _cart_clear(user_id):
    return requests.delete(f"{BASE_URL}/api/v1/cart/clear", headers=_user_headers(user_id), timeout=10)


def _extract_cart_items(payload):
    if isinstance(payload, dict):
        for key in ("items", "cart_items", "cartItems"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
        nested = payload.get("cart")
        if isinstance(nested, dict):
            for key in ("items", "cart_items", "cartItems"):
                value = nested.get(key)
                if isinstance(value, list):
                    return value
    if isinstance(payload, list):
        return payload
    return []


def _get_cart_total(payload):
    if not isinstance(payload, dict):
        return None
    for key in ("total", "cart_total", "cartTotal", "grand_total", "grandTotal"):
        value = payload.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    nested = payload.get("cart")
    if isinstance(nested, dict):
        for key in ("total", "cart_total", "cartTotal", "grand_total", "grandTotal"):
            value = nested.get(key)
            if isinstance(value, (int, float)):
                return float(value)
    return None


def test_cart_get_valid_returns_200():
    user_id = _get_existing_user_id()

    response = _cart_get(user_id)

    assert response.status_code == 200
    assert isinstance(response.json(), (dict, list))


def test_cart_get_missing_user_header_returns_400():
    response = requests.get(f"{BASE_URL}/api/v1/cart", headers=_admin_headers(), timeout=10)

    assert response.status_code == 400


def test_cart_get_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/cart", headers={"X-User-ID": str(user_id)}, timeout=10)

    assert response.status_code == 401


def test_cart_get_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/cart",
        headers={"X-Roll-Number": "abc", "X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_add_quantity_zero_or_negative_returns_400():
    user_id = _get_existing_user_id()
    product_id, _ = _get_in_stock_active_product()

    for qty in (0, -1):
        response = _cart_add(user_id, product_id, qty)
        assert response.status_code == 400


def test_cart_add_missing_user_header_returns_400():
    product_id, _ = _get_in_stock_active_product()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_admin_headers(),
        json={"product_id": product_id, "quantity": 1},
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_add_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()
    product_id, _ = _get_in_stock_active_product()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers={"X-User-ID": str(user_id)},
        json={"product_id": product_id, "quantity": 1},
        timeout=10,
    )

    assert response.status_code == 401


def test_cart_add_wrong_body_types_return_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"product_id": "not-an-int", "quantity": "1"},
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_add_missing_json_body_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_add_non_existent_product_returns_404():
    user_id = _get_existing_user_id()

    response = _cart_add(user_id, 2147483647, 1)

    assert response.status_code == 404


def test_cart_add_quantity_exceeds_stock_returns_400_when_stock_available():
    user_id = _get_existing_user_id()
    product_id, stock = _get_in_stock_active_product()

    if stock is None:
        # Deterministic fallback: choose an always-too-large quantity.
        response = _cart_add(user_id, product_id, 10**9)
        assert response.status_code == 400
    else:
        response = _cart_add(user_id, product_id, stock + 1)
        assert response.status_code == 400


def test_cart_add_quantity_exact_stock_accepted_when_stock_available():
    user_id = _get_existing_user_id()
    product_id, stock = _get_in_stock_active_product()

    _cart_clear(user_id)
    if stock is None or stock < 1:
        response = _cart_add(user_id, product_id, 1)
    else:
        response = _cart_add(user_id, product_id, stock)

    assert response.status_code in (200, 201)


def test_cart_add_valid_then_add_same_product_accumulates_quantity():
    user_id = _get_existing_user_id()
    selected = _get_active_product_with_stock_at_least(2)
    if selected is not None:
        product_id, _stock = selected
    else:
        product_id, _stock = _get_in_stock_active_product()

    _cart_clear(user_id)

    first = _cart_add(user_id, product_id, 1)
    assert first.status_code in (200, 201)

    second = _cart_add(user_id, product_id, 1)
    # If stock is 1, the second add may legitimately be rejected.
    assert second.status_code in (200, 201, 400)

    cart = _cart_get(user_id)
    assert cart.status_code == 200

    if second.status_code in (200, 201):
        items = _extract_cart_items(cart.json())
        matching = [i for i in items if _extract_item_product_id(i) == product_id]
        if matching:
            qty = _extract_item_quantity(matching[0])
            if qty is not None:
                assert qty >= 2


def test_cart_update_valid_quantity_changes_cart():
    user_id = _get_existing_user_id()
    selected = _get_active_product_with_stock_at_least(2)
    if selected is not None:
        product_id, stock = selected
    else:
        product_id, stock = _get_in_stock_active_product()

    _cart_clear(user_id)
    added = _cart_add(user_id, product_id, 1)
    assert added.status_code in (200, 201)

    updated = _cart_update(user_id, product_id, 2)
    if stock is not None and stock < 2:
        assert updated.status_code == 400
    else:
        assert updated.status_code in (200, 201)

    cart = _cart_get(user_id)
    assert cart.status_code == 200


def test_cart_update_quantity_invalid_returns_400():
    user_id = _get_existing_user_id()
    product_id, _ = _get_in_stock_active_product()

    response = _cart_update(user_id, product_id, 0)

    assert response.status_code == 400


def test_cart_update_missing_json_body_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/update",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_update_product_not_in_cart_returns_404():
    user_id = _get_existing_user_id()
    product_id, _ = _get_in_stock_active_product()

    _cart_clear(user_id)
    response = _cart_update(user_id, product_id, 1)

    assert response.status_code == 404


def test_cart_remove_product_not_in_cart_returns_404():
    user_id = _get_existing_user_id()

    _cart_clear(user_id)

    response = _cart_remove(user_id, 2147483647)

    assert response.status_code == 404


def test_cart_remove_missing_json_body_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/remove",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_remove_existing_product_succeeds_then_second_remove_returns_404():
    user_id = _get_existing_user_id()
    product_id, _ = _get_in_stock_active_product()

    _cart_clear(user_id)
    added = _cart_add(user_id, product_id, 1)
    assert added.status_code in (200, 201)

    removed = _cart_remove(user_id, product_id)
    assert removed.status_code in (200, 204)

    removed_again = _cart_remove(user_id, product_id)
    assert removed_again.status_code == 404


def test_cart_clear_valid_succeeds():
    user_id = _get_existing_user_id()

    response = _cart_clear(user_id)

    assert response.status_code in (200, 204)


def test_cart_subtotals_and_total_are_consistent_when_fields_present():
    user_id = _get_existing_user_id()
    product_id, stock = _get_in_stock_active_product()

    if stock is not None and stock < 1:
        return

    _cart_clear(user_id)
    added = _cart_add(user_id, product_id, 1)
    assert added.status_code in (200, 201)

    cart = _cart_get(user_id)
    assert cart.status_code == 200

    payload = cart.json()
    items = _extract_cart_items(payload)
    if not items:
        return

    computed_total = 0.0
    any_subtotal_checked = False
    for item in items:
        if not isinstance(item, dict):
            continue
        qty = item.get("quantity")
        unit_price = item.get("unit_price", item.get("price"))
        subtotal = item.get("subtotal")
        if isinstance(qty, int) and isinstance(unit_price, (int, float)) and isinstance(subtotal, (int, float)):
            assert float(subtotal) == float(qty) * float(unit_price)
            any_subtotal_checked = True
        if isinstance(subtotal, (int, float)):
            computed_total += float(subtotal)

    if not any_subtotal_checked:
        return

    reported_total = _get_cart_total(payload)
    if reported_total is None:
        return

    assert abs(reported_total - computed_total) < 1e-6


def test_cart_total_equals_sum_of_two_item_subtotals_when_available():
    user_id = _get_existing_user_id()

    (pid1, stock1), (pid2, stock2) = _get_two_distinct_active_products()
    if stock1 is not None and stock1 < 1:
        return
    if stock2 is not None and stock2 < 1:
        return

    _cart_clear(user_id)
    r1 = _cart_add(user_id, pid1, 1)
    assert r1.status_code in (200, 201)
    r2 = _cart_add(user_id, pid2, 1)
    assert r2.status_code in (200, 201)

    cart = _cart_get(user_id)
    assert cart.status_code == 200
    payload = cart.json()
    items = _extract_cart_items(payload)
    if len(items) < 2:
        return

    subtotals = []
    for item in items:
        if not isinstance(item, dict):
            continue
        subtotal = item.get("subtotal")
        if isinstance(subtotal, (int, float)):
            subtotals.append(float(subtotal))

    if len(subtotals) < 2:
        return

    reported_total = _get_cart_total(payload)
    if reported_total is None:
        return

    assert abs(reported_total - sum(subtotals)) < 1e-6


def test_cart_add_quantity_float_rejected_with_400():
    user_id = _get_existing_user_id()
    product_id, _ = _get_in_stock_active_product()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"product_id": product_id, "quantity": 1.5},
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_add_missing_product_id_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/add",
        headers=_user_headers(user_id),
        json={"quantity": 1},
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_update_missing_product_id_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/update",
        headers=_user_headers(user_id),
        json={"quantity": 1},
        timeout=10,
    )

    assert response.status_code == 400


def test_cart_remove_missing_product_id_returns_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/cart/remove",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400
