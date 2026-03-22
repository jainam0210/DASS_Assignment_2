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


def _extract_points(payload):
    if isinstance(payload, dict):
        for key in ("points", "loyalty_points", "loyaltyPoints"):
            value = payload.get(key)
            if isinstance(value, int):
                return value
        nested = payload.get("loyalty")
        if isinstance(nested, dict):
            for key in ("points", "loyalty_points", "loyaltyPoints"):
                value = nested.get(key)
                if isinstance(value, int):
                    return value
    return None


def _get_points(user_id):
    resp = requests.get(f"{BASE_URL}/api/v1/loyalty", headers=_user_headers(user_id), timeout=10)
    assert resp.status_code == 200
    points = _extract_points(resp.json())
    if points is None:
        # fallback to admin user record
        admin = requests.get(f"{BASE_URL}/api/v1/admin/users/{user_id}", headers=_admin_headers(), timeout=10)
        assert admin.status_code == 200
        points = _extract_points(admin.json())
    if points is None:
        pytest.fail("Could not infer loyalty points from payload")
    return points


def _redeem(user_id, amount):
    return requests.post(
        f"{BASE_URL}/api/v1/loyalty/redeem",
        headers=_user_headers(user_id),
        json={"amount": amount},
        timeout=10,
    )


def test_loyalty_get_valid_returns_200():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/loyalty", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), (dict, list))


def test_loyalty_get_missing_user_header_returns_400():
    response = requests.get(f"{BASE_URL}/api/v1/loyalty", headers=_admin_headers(), timeout=10)

    assert response.status_code == 400


def test_loyalty_get_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/loyalty",
        headers={"X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 401


def test_loyalty_redeem_amount_less_than_1_rejected():
    user_id = _get_existing_user_id()

    for amount in (0, -1):
        response = _redeem(user_id, amount)
        assert response.status_code == 400


def test_loyalty_redeem_missing_amount_field_rejected():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/loyalty/redeem",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_loyalty_redeem_amount_wrong_type_rejected():
    user_id = _get_existing_user_id()

    response = _redeem(user_id, "1")

    assert response.status_code == 400


def test_loyalty_redeem_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/loyalty/redeem",
        headers={"X-User-ID": str(user_id)},
        json={"amount": 1},
        timeout=10,
    )

    assert response.status_code == 401


def test_loyalty_redeem_more_than_available_points_rejected():
    user_id = _get_existing_user_id()

    points = _get_points(user_id)
    response = _redeem(user_id, points + 1)

    assert response.status_code == 400


def test_loyalty_redeem_valid_decreases_points_exactly_when_points_available():
    user_id = _get_existing_user_id()

    points = _get_points(user_id)
    if points < 1:
        # Deterministic behavior per spec: if you don't have enough points, redeem must be rejected.
        rejected = _redeem(user_id, 1)
        assert rejected.status_code == 400
        return

    before = points
    response = _redeem(user_id, 1)

    if response.status_code != 200:
        pytest.fail(
            f"Expected redeem success (200) when points >= 1, got {response.status_code}. "
            f"Body: {response.text}"
        )

    after = _get_points(user_id)
    assert after == before - 1
