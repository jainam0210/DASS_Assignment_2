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