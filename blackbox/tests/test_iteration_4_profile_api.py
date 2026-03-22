import pytest
import requests

BASE_URL = "http://localhost:8080"


def _admin_headers(roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number)}


def _user_headers(user_id, roll_number=2024101057):
    return {"X-Roll-Number": str(roll_number), "X-User-ID": str(user_id)}


def _extract_users_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("users", "data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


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
        pytest.skip("No users available to test profile endpoints")

    user_id = _extract_user_id(users[0])
    if user_id is None:
        pytest.skip("Could not infer user_id from admin users payload")

    return user_id


def _extract_profile_fields(profile_payload):
    if not isinstance(profile_payload, dict):
        return "Test User", "9999999999"

    name = profile_payload.get("name")
    if not isinstance(name, str) or not name.strip():
        name = "Test User"

    phone = profile_payload.get("phone")
    if not isinstance(phone, str):
        phone = profile_payload.get("phone_number")
    if not isinstance(phone, str) or not phone.isdigit() or len(phone) != 10:
        phone = "9999999999"

    return name, phone


def test_profile_get_valid_request_returns_200_and_profile_object():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/profile", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)


def test_profile_get_missing_user_header_returns_400():
    response = requests.get(f"{BASE_URL}/api/v1/profile", headers=_admin_headers(), timeout=10)

    assert response.status_code == 400


def test_profile_get_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/profile",
        headers={"X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 401


def test_profile_get_wrong_user_header_type_returns_400():
    response = requests.get(
        f"{BASE_URL}/api/v1/profile",
        headers={"X-Roll-Number": "2024101057", "X-User-ID": "abc"},
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_get_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/profile",
        headers={"X-Roll-Number": "bad-roll", "X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 400


@pytest.mark.parametrize("invalid_user_id", [0, -1])
def test_profile_get_user_id_boundary_non_positive_returns_400(invalid_user_id):
    response = requests.get(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(invalid_user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_valid_payload_returns_200():
    user_id = _get_existing_user_id()
    current = requests.get(f"{BASE_URL}/api/v1/profile", headers=_user_headers(user_id), timeout=10)
    assert current.status_code == 200

    name, phone = _extract_profile_fields(current.json())
    payload = {"name": name, "phone": phone}

    response = requests.put(f"{BASE_URL}/api/v1/profile", headers=_user_headers(user_id), json=payload, timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_profile_put_missing_required_field_returns_400():
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(user_id),
        json={"name": "Valid Name"},
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers={"X-User-ID": str(user_id)},
        json={"name": "Valid Name", "phone": "9999999999"},
        timeout=10,
    )

    assert response.status_code == 401


def test_profile_put_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers={"X-Roll-Number": "not-an-int", "X-User-ID": str(user_id)},
        json={"name": "Valid Name", "phone": "9999999999"},
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_missing_user_header_returns_400():
    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_admin_headers(),
        json={"name": "Valid Name", "phone": "9999999999"},
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_wrong_user_header_type_returns_400():
    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers={"X-Roll-Number": "2024101057", "X-User-ID": "abc"},
        json={"name": "Valid Name", "phone": "9999999999"},
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_wrong_data_types_returns_400():
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(user_id),
        json={"name": 12345, "phone": [1, 2, 3]},
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_phone_non_digits_rejected_with_400():
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(user_id),
        json={"name": "Valid Name", "phone": "12345abcde"},
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_boundary_valid_name_lengths_accepted():
    user_id = _get_existing_user_id()
    current = requests.get(f"{BASE_URL}/api/v1/profile", headers=_user_headers(user_id), timeout=10)
    assert current.status_code == 200
    _, phone = _extract_profile_fields(current.json())

    for name in ("A" * 2, "B" * 50):
        response = requests.put(
            f"{BASE_URL}/api/v1/profile",
            headers=_user_headers(user_id),
            json={"name": name, "phone": phone},
            timeout=10,
        )
        assert response.status_code == 200


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "A", "phone": "9999999999"},
        {"name": "A" * 51, "phone": "9999999999"},
        {"name": "Valid Name", "phone": "123456789"},
        {"name": "Valid Name", "phone": "12345678901"},
    ],
)
def test_profile_put_boundary_values_invalid_returns_400(payload):
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(user_id),
        json=payload,
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_missing_json_body_returns_400():
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_profile_put_persists_name_change_when_name_field_present():
    user_id = _get_existing_user_id()

    current = requests.get(f"{BASE_URL}/api/v1/profile", headers=_user_headers(user_id), timeout=10)
    assert current.status_code == 200
    current_payload = current.json()
    if not isinstance(current_payload, dict):
        pytest.skip("Profile payload is not a dict")
    if "name" not in current_payload:
        pytest.skip("Profile payload does not expose name field")

    _, phone = _extract_profile_fields(current_payload)
    new_name = "Persist Test"

    put_resp = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(user_id),
        json={"name": new_name, "phone": phone},
        timeout=10,
    )
    assert put_resp.status_code == 200

    after = requests.get(f"{BASE_URL}/api/v1/profile", headers=_user_headers(user_id), timeout=10)
    assert after.status_code == 200
    after_payload = after.json()
    if isinstance(after_payload, dict) and "name" in after_payload:
        assert after_payload["name"] == new_name


def test_profile_put_leading_zero_phone_accepted_when_possible():
    user_id = _get_existing_user_id()

    current = requests.get(f"{BASE_URL}/api/v1/profile", headers=_user_headers(user_id), timeout=10)
    assert current.status_code == 200
    name, _ = _extract_profile_fields(current.json())

    response = requests.put(
        f"{BASE_URL}/api/v1/profile",
        headers=_user_headers(user_id),
        json={"name": name, "phone": "0123456789"},
        timeout=10,
    )

    assert response.status_code == 200