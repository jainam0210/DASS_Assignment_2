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


def _extract_product_id(product_obj):
    if not isinstance(product_obj, dict):
        return None
    for key in ("product_id", "id", "productId"):
        value = product_obj.get(key)
        if isinstance(value, int) and value > 0:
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
        return None
    for key in ("is_active", "active"):
        value = product_obj.get(key)
        if isinstance(value, bool):
            return value
    status = product_obj.get("status")
    if isinstance(status, str):
        normalized = status.strip().lower()
        if normalized in ("active", "inactive"):
            return normalized == "active"
    return None


def _extract_category(product_obj):
    if not isinstance(product_obj, dict):
        return None
    for key in ("category", "product_category", "productCategory"):
        value = product_obj.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def test_products_list_valid_returns_200_and_collection():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), (list, dict))


def test_products_list_missing_user_header_returns_400():
    response = requests.get(f"{BASE_URL}/api/v1/products", headers=_admin_headers(), timeout=10)

    assert response.status_code == 400


def test_products_list_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/products", headers={"X-User-ID": str(user_id)}, timeout=10)

    assert response.status_code == 401


def test_products_list_contains_only_active_products_when_activity_flag_available():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert response.status_code == 200

    products = _extract_list(response.json(), keys=("products",))
    if not products:
        pytest.skip("No products returned; cannot validate active-only constraint")

    # Only enforce if the API actually provides an activity signal in the payload.
    active_flags = [_is_active(p) for p in products]
    if all(flag is None for flag in active_flags):
        pytest.skip("No activity field found in product objects; cannot assert active-only constraint")

    assert all(flag is True for flag in active_flags if flag is not None)


def test_products_list_prices_match_admin_database_when_id_and_price_available():
    user_id = _get_existing_user_id()

    user_list = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert user_list.status_code == 200
    user_products = _extract_list(user_list.json(), keys=("products",))
    if not user_products:
        pytest.skip("No products in user list; cannot validate prices")

    admin_list = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert admin_list.status_code == 200
    admin_products = _extract_list(admin_list.json(), keys=("products",))
    if not admin_products:
        pytest.skip("No products in admin list; cannot cross-check prices")

    admin_price_by_id = {}
    for prod in admin_products:
        pid = _extract_product_id(prod)
        price = _extract_price(prod)
        if pid is not None and price is not None:
            admin_price_by_id[pid] = price

    # Validate a small sample (first 10) to keep test execution fast later.
    checked = 0
    for prod in user_products:
        pid = _extract_product_id(prod)
        user_price = _extract_price(prod)
        if pid is None or user_price is None:
            continue
        if pid not in admin_price_by_id:
            continue
        assert user_price == admin_price_by_id[pid]
        checked += 1
        if checked >= 10:
            break

    if checked == 0:
        pytest.skip("Could not find comparable (id, price) pairs between user and admin payloads")


def test_product_by_id_valid_existing_returns_200():
    user_id = _get_existing_user_id()

    list_response = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200

    products = _extract_list(list_response.json(), keys=("products",))
    if not products:
        pytest.skip("No products available to test /products/{product_id}")

    product_id = _extract_product_id(products[0])
    if product_id is None:
        pytest.skip("Could not infer product_id from /products list")

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_product_by_id_non_existent_returns_404():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/products/2147483647",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 404


def test_product_by_id_missing_user_header_returns_400():
    user_id = _get_existing_user_id()
    product_id = _extract_product_id({"id": 1})

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 400


def test_product_by_id_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    list_response = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200
    products = _extract_list(list_response.json(), keys=("products",))
    if not products:
        pytest.skip("No products available")
    product_id = _extract_product_id(products[0])
    if product_id is None:
        pytest.skip("Could not infer product_id")

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}",
        headers={"X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 401


def test_product_by_id_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    list_response = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert list_response.status_code == 200
    products = _extract_list(list_response.json(), keys=("products",))
    if not products:
        pytest.skip("No products available")
    product_id = _extract_product_id(products[0])
    if product_id is None:
        pytest.skip("Could not infer product_id")

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}",
        headers={"X-Roll-Number": "bad", "X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 400


@pytest.mark.parametrize("product_id", [0, -1])
def test_product_by_id_non_positive_id_rejected(product_id):
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}",
        headers=_user_headers(user_id),
        timeout=10,
    )

    # Spec only guarantees 404 for non-existent products; non-positive ids can be treated as non-existent.
    assert response.status_code in (400, 404)


def test_products_list_sort_by_price_asc_is_non_decreasing_when_prices_present():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/products",
        headers=_user_headers(user_id),
        params={"sort": "price_asc"},
        timeout=10,
    )
    assert response.status_code == 200

    products = _extract_list(response.json(), keys=("products",))
    if not products:
        pytest.skip("No products returned")

    prices = []
    for p in products:
        price = _extract_price(p)
        if price is not None:
            prices.append(price)
        if len(prices) >= 10:
            break

    if len(prices) < 3:
        pytest.skip("Insufficient numeric prices to validate sorting")

    assert prices == sorted(prices)


def test_products_list_filter_by_category_returns_only_that_category_when_category_present():
    user_id = _get_existing_user_id()

    base = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert base.status_code == 200
    products = _extract_list(base.json(), keys=("products",))
    if not products:
        pytest.skip("No products returned")

    category = None
    for p in products:
        category = _extract_category(p)
        if category is not None:
            break

    if category is None:
        pytest.skip("No category field found in product objects")

    filtered = requests.get(
        f"{BASE_URL}/api/v1/products",
        headers=_user_headers(user_id),
        params={"category": category},
        timeout=10,
    )
    assert filtered.status_code == 200
    filtered_products = _extract_list(filtered.json(), keys=("products",))
    if not filtered_products:
        pytest.skip("Category filter returned no products; cannot validate")

    for p in filtered_products[:20]:
        cat = _extract_category(p)
        if cat is not None:
            assert cat == category


def test_products_list_search_by_name_does_not_error():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/products",
        headers=_user_headers(user_id),
        params={"search": "a"},
        timeout=10,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), (list, dict))


def test_inactive_product_is_not_accessible_via_user_detail_endpoint_when_inactive_flag_available():
    user_id = _get_existing_user_id()

    admin_list = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    assert admin_list.status_code == 200
    admin_products = _extract_list(admin_list.json(), keys=("products",))
    if not admin_products:
        pytest.skip("No products in admin list")

    inactive_id = None
    for prod in admin_products:
        active = _is_active(prod)
        pid = _extract_product_id(prod)
        if pid is None:
            continue
        if active is False:
            inactive_id = pid
            break

    if inactive_id is None:
        pytest.skip("No inactive product found in admin payload")

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{inactive_id}",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 404
