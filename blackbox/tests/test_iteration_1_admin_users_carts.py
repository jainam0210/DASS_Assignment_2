import pytest
import requests

BASE_URL = "http://localhost:8080"


def _admin_headers(roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number)}


def _extract_users_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("users", "data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_carts_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("carts", "data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_user_id(user_obj):
    if not isinstance(user_obj, dict):
        return None
    for key in ("user_id", "id", "userId"):
        if key in user_obj and isinstance(user_obj[key], int):
            return user_obj[key]
    return None


def _extract_numeric_field(obj, keys):
    if not isinstance(obj, dict):
        return None
    for key in keys:
        value = obj.get(key)
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, dict):
            inner = value.get("balance")
            if isinstance(inner, (int, float)):
                return float(inner)
    return None


def _extract_items_list(cart_obj):
    if not isinstance(cart_obj, dict):
        return []
    for key in ("items", "cart_items", "cartItems"):
        value = cart_obj.get(key)
        if isinstance(value, list):
            return value
    nested = cart_obj.get("cart")
    if isinstance(nested, dict):
        for key in ("items", "cart_items", "cartItems"):
            value = nested.get(key)
            if isinstance(value, list):
                return value
    return []


def test_admin_users_valid_request_returns_200_and_collection():
    response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, (list, dict))


def test_admin_users_valid_without_x_user_id_header():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users",
        headers={"X-Roll-Number": "2024101057"},
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_users_missing_roll_header_returns_401():
    response = requests.get(f"{BASE_URL}/api/v1/admin/users", timeout=10)

    assert response.status_code == 401


def test_admin_users_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users",
        headers={"X-Roll-Number": "abc123"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_users_roll_header_boundary_high_int_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users",
        headers=_admin_headers(2147483647),
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_user_by_id_valid_existing_user_returns_200():
    users_response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)
    assert users_response.status_code == 200

    users_payload = users_response.json()
    users = _extract_users_list(users_payload)
    if not users:
        pytest.skip("No users returned by admin users endpoint; cannot validate single-user retrieval")

    user_id = _extract_user_id(users[0])
    if user_id is None:
        pytest.skip("Could not infer user_id field from /admin/users payload")

    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users/{user_id}",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)


@pytest.mark.parametrize("invalid_user_id", [0, -1])
def test_admin_user_by_id_boundary_non_positive_returns_client_error(invalid_user_id):
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users/{invalid_user_id}",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code in (400, 404)


def test_admin_user_by_id_boundary_high_value_non_existent_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users/2147483647",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_user_by_id_missing_roll_header_returns_401():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users/1",
        timeout=10,
    )

    assert response.status_code == 401


def test_admin_user_by_id_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users/1",
        headers={"X-Roll-Number": "not-an-int"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_user_by_id_invalid_path_parameter_type_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/users/abc",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_users_user_ids_positive_and_unique_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    users = _extract_users_list(response.json())
    if not users:
        pytest.skip("No users returned")

    user_ids = [uid for uid in (_extract_user_id(u) for u in users) if isinstance(uid, int)]
    if not user_ids:
        pytest.skip("No user_id field available to validate")

    assert all(uid > 0 for uid in user_ids)
    assert len(user_ids) == len(set(user_ids))


def test_admin_user_by_id_response_id_matches_requested_when_field_present():
    users_response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)
    assert users_response.status_code == 200

    users = _extract_users_list(users_response.json())
    if not users:
        pytest.skip("No users returned")

    user_id = _extract_user_id(users[0])
    if user_id is None:
        pytest.skip("Could not infer user_id")

    response = requests.get(f"{BASE_URL}/api/v1/admin/users/{user_id}", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)

    returned_id = _extract_user_id(payload) or _extract_user_id(payload.get("user", {}))
    if returned_id is not None:
        assert returned_id == user_id


def test_admin_users_wallet_balance_and_loyalty_points_non_negative_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    users = _extract_users_list(response.json())
    if not users:
        pytest.skip("No users returned")

    checked = 0
    for user in users[:25]:
        wallet = _extract_numeric_field(user, keys=("wallet_balance", "walletBalance", "wallet"))
        points = user.get("loyalty_points", user.get("loyaltyPoints"))

        if wallet is not None:
            assert wallet >= 0
            checked += 1
        if isinstance(points, int):
            assert points >= 0
            checked += 1

    if checked == 0:
        pytest.skip("No wallet/loyalty fields exposed; cannot validate")


def test_admin_carts_valid_request_returns_200_and_collection():
    response = requests.get(f"{BASE_URL}/api/v1/admin/carts", headers=_admin_headers(), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    carts = _extract_carts_list(payload)
    assert isinstance(payload, (list, dict))
    assert isinstance(carts, list)


def test_admin_carts_missing_roll_header_returns_401():
    response = requests.get(f"{BASE_URL}/api/v1/admin/carts", timeout=10)

    assert response.status_code == 401


def test_admin_carts_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/carts",
        headers={"X-Roll-Number": "not-an-integer"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_carts_roll_header_boundary_high_int_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/carts",
        headers=_admin_headers(2147483647),
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_carts_valid_without_x_user_id_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/carts",
        headers={"X-Roll-Number": "2024101057"},
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_carts_invalid_path_parameter_type_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/carts/abc",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_carts_item_quantities_non_negative_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/carts", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    carts = _extract_carts_list(response.json())
    if not carts:
        pytest.skip("No carts returned")

    any_checked = False
    for cart in carts[:25]:
        items = _extract_items_list(cart)
        for item in items:
            if not isinstance(item, dict):
                continue
            qty = item.get("quantity")
            if isinstance(qty, int):
                assert qty >= 0
                any_checked = True

    if not any_checked:
        pytest.skip("No item quantities exposed; cannot validate")


def test_admin_carts_totals_non_negative_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/carts", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    carts = _extract_carts_list(response.json())
    if not carts:
        pytest.skip("No carts returned")

    any_checked = False
    for cart in carts[:25]:
        total = _extract_numeric_field(cart, keys=("total", "cart_total", "cartTotal", "grand_total", "grandTotal"))
        if total is not None:
            assert total >= 0
            any_checked = True

    if not any_checked:
        pytest.skip("No cart totals exposed; cannot validate")