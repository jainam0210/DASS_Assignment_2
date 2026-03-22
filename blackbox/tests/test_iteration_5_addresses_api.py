import uuid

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
        pytest.skip("No users available to test user-scoped endpoints")

    user_id = _extract_user_id(users[0])
    if user_id is None:
        pytest.skip("Could not infer user_id from admin users payload")

    return user_id


def _extract_addresses_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("addresses", "data", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []


def _extract_address_id(address_obj):
    if not isinstance(address_obj, dict):
        return None
    for key in ("address_id", "id", "addressId"):
        value = address_obj.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return None


def _extract_is_default(address_obj):
    if not isinstance(address_obj, dict):
        return None
    value = address_obj.get("is_default", address_obj.get("isDefault"))
    if isinstance(value, bool):
        return value
    return None


def _post_address(user_id, payload):
    return requests.post(
        f"{BASE_URL}/api/v1/addresses",
        headers=_user_headers(user_id),
        json=payload,
        timeout=10,
    )


def _make_valid_address_payload(is_default=False):
    unique = uuid.uuid4().hex[:8]
    return {
        "label": "HOME",
        "street": f"Street {unique} 12345",
        "city": "Hyderabad",
        "pincode": "500001",
        "is_default": bool(is_default),
    }


def test_addresses_get_valid_returns_200_and_collection():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/addresses", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), (list, dict))


def test_addresses_get_missing_user_header_returns_400():
    response = requests.get(f"{BASE_URL}/api/v1/addresses", headers=_admin_headers(), timeout=10)

    assert response.status_code == 400


def test_addresses_get_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/addresses", headers={"X-User-ID": str(user_id)}, timeout=10)

    assert response.status_code == 401


def test_addresses_post_valid_payload_returns_success_and_address_object():
    user_id = _get_existing_user_id()

    response = _post_address(user_id, _make_valid_address_payload(is_default=False))

    assert response.status_code in (200, 201)
    payload = response.json()
    assert isinstance(payload, dict)


@pytest.mark.parametrize(
    "payload",
    [
        {"label": "WORK", "street": "12345", "city": "Hyderabad", "pincode": "500001", "is_default": False},
        {"label": "HOME", "street": "1234", "city": "Hyderabad", "pincode": "500001", "is_default": False},
        {"label": "HOME", "street": "X" * 101, "city": "Hyderabad", "pincode": "500001", "is_default": False},
        {"label": "HOME", "street": "12345", "city": "A", "pincode": "500001", "is_default": False},
        {"label": "HOME", "street": "12345", "city": "X" * 51, "pincode": "500001", "is_default": False},
        {"label": "HOME", "street": "12345", "city": "Hyderabad", "pincode": "12345", "is_default": False},
        {"label": "HOME", "street": "12345", "city": "Hyderabad", "pincode": "1234567", "is_default": False},
        {"label": "HOME", "street": "12345", "city": "Hyderabad", "pincode": "abcdef", "is_default": False},
    ],
)
def test_addresses_post_invalid_payload_returns_400(payload):
    user_id = _get_existing_user_id()

    response = _post_address(user_id, payload)

    assert response.status_code == 400


def test_addresses_post_missing_user_header_returns_400():
    response = requests.post(
        f"{BASE_URL}/api/v1/addresses",
        headers=_admin_headers(),
        json=_make_valid_address_payload(),
        timeout=10,
    )

    assert response.status_code == 400


def test_addresses_put_update_street_returns_updated_data():
    user_id = _get_existing_user_id()

    created = _post_address(user_id, _make_valid_address_payload(is_default=False))
    assert created.status_code in (200, 201)

    created_payload = created.json()
    address_id = _extract_address_id(created_payload) or _extract_address_id(created_payload.get("address", {}))
    if address_id is None:
        pytest.skip("Could not infer address_id from POST /addresses response")

    new_street = f"Updated Street {uuid.uuid4().hex[:8]} 12345"
    response = requests.put(
        f"{BASE_URL}/api/v1/addresses/{address_id}",
        headers=_user_headers(user_id),
        json={"street": new_street, "is_default": False},
        timeout=10,
    )

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)

    # Spec: response must reflect updated data (not the old data)
    if "street" in payload:
        assert payload["street"] == new_street
    elif isinstance(payload.get("address"), dict) and "street" in payload["address"]:
        assert payload["address"]["street"] == new_street


@pytest.mark.parametrize(
    "payload",
    [
        {"label": "OFFICE", "street": "New Street 12345", "is_default": False},
        {"city": "Mumbai", "street": "New Street 12345", "is_default": False},
        {"pincode": "400001", "street": "New Street 12345", "is_default": False},
    ],
)
def test_addresses_put_attempt_to_change_immutable_fields_rejected(payload):
    user_id = _get_existing_user_id()

    created = _post_address(user_id, _make_valid_address_payload(is_default=False))
    assert created.status_code in (200, 201)

    created_payload = created.json()
    address_id = _extract_address_id(created_payload) or _extract_address_id(created_payload.get("address", {}))
    if address_id is None:
        pytest.skip("Could not infer address_id from POST /addresses response")

    response = requests.put(
        f"{BASE_URL}/api/v1/addresses/{address_id}",
        headers=_user_headers(user_id),
        json=payload,
        timeout=10,
    )

    assert response.status_code == 400


def test_addresses_put_non_existent_returns_404():
    user_id = _get_existing_user_id()

    response = requests.put(
        f"{BASE_URL}/api/v1/addresses/2147483647",
        headers=_user_headers(user_id),
        json={"street": "New Street 12345", "is_default": False},
        timeout=10,
    )

    assert response.status_code == 404


def test_addresses_delete_non_existent_returns_404():
    user_id = _get_existing_user_id()

    response = requests.delete(
        f"{BASE_URL}/api/v1/addresses/2147483647",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 404


def test_addresses_delete_existing_address_succeeds():
    user_id = _get_existing_user_id()

    created = _post_address(user_id, _make_valid_address_payload(is_default=False))
    assert created.status_code in (200, 201)

    created_payload = created.json()
    address_id = _extract_address_id(created_payload) or _extract_address_id(created_payload.get("address", {}))
    if address_id is None:
        pytest.skip("Could not infer address_id from POST /addresses response")

    response = requests.delete(
        f"{BASE_URL}/api/v1/addresses/{address_id}",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code in (200, 204)


def test_addresses_post_label_other_accepted():
    user_id = _get_existing_user_id()

    payload = _make_valid_address_payload(is_default=False)
    payload["label"] = "OTHER"
    response = _post_address(user_id, payload)

    assert response.status_code in (200, 201)


def test_addresses_post_label_lowercase_rejected():
    user_id = _get_existing_user_id()

    payload = _make_valid_address_payload(is_default=False)
    payload["label"] = "home"
    response = _post_address(user_id, payload)

    assert response.status_code == 400


def test_addresses_post_is_default_wrong_type_rejected():
    user_id = _get_existing_user_id()

    payload = _make_valid_address_payload(is_default=False)
    payload["is_default"] = "true"
    response = _post_address(user_id, payload)

    assert response.status_code == 400


def test_addresses_put_is_default_wrong_type_rejected():
    user_id = _get_existing_user_id()

    created = _post_address(user_id, _make_valid_address_payload(is_default=False))
    assert created.status_code in (200, 201)
    created_payload = created.json()
    address_id = _extract_address_id(created_payload) or _extract_address_id(created_payload.get("address", {}))
    if address_id is None:
        pytest.skip("Could not infer address_id from POST /addresses response")

    response = requests.put(
        f"{BASE_URL}/api/v1/addresses/{address_id}",
        headers=_user_headers(user_id),
        json={"street": "Valid Street 12345", "is_default": "false"},
        timeout=10,
    )

    assert response.status_code == 400


def test_addresses_post_missing_json_body_rejected():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/addresses",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_addresses_put_missing_json_body_rejected():
    user_id = _get_existing_user_id()

    created = _post_address(user_id, _make_valid_address_payload(is_default=False))
    assert created.status_code in (200, 201)
    created_payload = created.json()
    address_id = _extract_address_id(created_payload) or _extract_address_id(created_payload.get("address", {}))
    if address_id is None:
        pytest.skip("Could not infer address_id from POST /addresses response")

    response = requests.put(
        f"{BASE_URL}/api/v1/addresses/{address_id}",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_addresses_default_uniqueness_enforced_when_creating_multiple_defaults():
    user_id = _get_existing_user_id()

    first = _post_address(user_id, _make_valid_address_payload(is_default=True))
    assert first.status_code in (200, 201)
    first_payload = first.json()
    first_id = _extract_address_id(first_payload) or _extract_address_id(first_payload.get("address", {}))
    if first_id is None:
        pytest.skip("Could not infer first address_id from POST /addresses response")

    second = _post_address(user_id, _make_valid_address_payload(is_default=True))
    assert second.status_code in (200, 201)
    second_payload = second.json()
    second_id = _extract_address_id(second_payload) or _extract_address_id(second_payload.get("address", {}))
    if second_id is None:
        pytest.skip("Could not infer second address_id from POST /addresses response")

    response = requests.get(f"{BASE_URL}/api/v1/addresses", headers=_user_headers(user_id), timeout=10)
    assert response.status_code == 200
    addresses = _extract_addresses_list(response.json())
    if not addresses:
        pytest.skip("GET /addresses did not return a list; cannot validate default uniqueness")

    defaults = [a for a in addresses if _extract_is_default(a) is True]
    assert len(defaults) <= 1

    # If the API exposes both addresses, verify the latest default won.
    by_id = {(_extract_address_id(a)): a for a in addresses if isinstance(a, dict)}
    if first_id in by_id and second_id in by_id:
        assert _extract_is_default(by_id[second_id]) is True
        assert _extract_is_default(by_id[first_id]) is False
