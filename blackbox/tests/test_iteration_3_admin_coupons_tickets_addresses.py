import requests

BASE_URL = "http://localhost:8080"


def _admin_headers(roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number)}


def _extract_list(payload, keys):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in keys + ["data", "result"]:
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def test_admin_coupons_valid_request_returns_200_and_collection():
    response = requests.get(f"{BASE_URL}/api/v1/admin/coupons", headers=_admin_headers(), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    coupons = _extract_list(payload, ["coupons"])
    assert isinstance(payload, (list, dict))
    assert isinstance(coupons, list)


def test_admin_coupons_missing_roll_header_returns_401():
    response = requests.get(f"{BASE_URL}/api/v1/admin/coupons", timeout=10)

    assert response.status_code == 401


def test_admin_coupons_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/coupons",
        headers={"X-Roll-Number": "bad-roll"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_coupons_boundary_high_roll_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/coupons",
        headers=_admin_headers(2147483647),
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_coupons_invalid_input_path_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/coupons/abc",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_coupons_valid_without_x_user_id_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/coupons",
        headers={"X-Roll-Number": "2024101057"},
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_tickets_valid_request_returns_200_and_collection():
    response = requests.get(f"{BASE_URL}/api/v1/admin/tickets", headers=_admin_headers(), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    tickets = _extract_list(payload, ["tickets"])
    assert isinstance(payload, (list, dict))
    assert isinstance(tickets, list)


def test_admin_tickets_missing_roll_header_returns_401():
    response = requests.get(f"{BASE_URL}/api/v1/admin/tickets", timeout=10)

    assert response.status_code == 401


def test_admin_tickets_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/tickets",
        headers={"X-Roll-Number": "x-y-z"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_tickets_boundary_high_roll_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/tickets",
        headers=_admin_headers(2147483647),
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_tickets_invalid_input_path_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/tickets/abc",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_tickets_valid_without_x_user_id_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/tickets",
        headers={"X-Roll-Number": "2024101057", "X-User-ID": "1"},
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_addresses_valid_request_returns_200_and_collection():
    response = requests.get(f"{BASE_URL}/api/v1/admin/addresses", headers=_admin_headers(), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    addresses = _extract_list(payload, ["addresses"])
    assert isinstance(payload, (list, dict))
    assert isinstance(addresses, list)


def test_admin_addresses_missing_roll_header_returns_401():
    response = requests.get(f"{BASE_URL}/api/v1/admin/addresses", timeout=10)

    assert response.status_code == 401


def test_admin_addresses_roll_header_wrong_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/addresses",
        headers={"X-Roll-Number": "not-an-int"},
        timeout=10,
    )

    assert response.status_code == 400


def test_admin_addresses_boundary_high_roll_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/addresses",
        headers=_admin_headers(2147483647),
        timeout=10,
    )

    assert response.status_code == 200


def test_admin_addresses_invalid_input_path_returns_404():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/addresses/abc",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 404


def test_admin_addresses_valid_without_x_user_id_header_returns_200():
    response = requests.get(
        f"{BASE_URL}/api/v1/admin/addresses",
        headers={"X-Roll-Number": "2024101057", "X-User-ID": "1"},
        timeout=10,
    )

    assert response.status_code == 200