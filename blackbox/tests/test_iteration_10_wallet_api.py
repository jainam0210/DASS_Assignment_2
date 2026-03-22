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


def _wallet_get_balance_from_payload(payload):
    if isinstance(payload, dict):
        for key in ("balance", "wallet_balance", "walletBalance"):
            value = payload.get(key)
            if isinstance(value, (int, float)):
                return float(value)
        nested = payload.get("wallet")
        if isinstance(nested, dict):
            for key in ("balance", "wallet_balance", "walletBalance"):
                value = nested.get(key)
                if isinstance(value, (int, float)):
                    return float(value)
    return None


def _admin_get_wallet_balance(user_id):
    response = requests.get(f"{BASE_URL}/api/v1/admin/users/{user_id}", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200
    payload = response.json()
    if not isinstance(payload, dict):
        return None

    for key in ("wallet_balance", "walletBalance", "wallet"):
        value = payload.get(key)
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, dict):
            inner = value.get("balance")
            if isinstance(inner, (int, float)):
                return float(inner)
    return None


def _wallet_get(user_id):
    response = requests.get(f"{BASE_URL}/api/v1/wallet", headers=_user_headers(user_id), timeout=10)
    assert response.status_code == 200
    payload = response.json()
    balance = _wallet_get_balance_from_payload(payload)
    if balance is None:
        balance = _admin_get_wallet_balance(user_id)
    if balance is None:
        pytest.fail("Could not infer wallet balance from API/admin payload")
    return balance


def _wallet_add(user_id, amount):
    return requests.post(
        f"{BASE_URL}/api/v1/wallet/add",
        headers=_user_headers(user_id),
        json={"amount": amount},
        timeout=10,
    )


def _wallet_pay(user_id, amount):
    return requests.post(
        f"{BASE_URL}/api/v1/wallet/pay",
        headers=_user_headers(user_id),
        json={"amount": amount},
        timeout=10,
    )


def test_wallet_get_valid_returns_200_and_balance():
    user_id = _get_existing_user_id()

    response = requests.get(f"{BASE_URL}/api/v1/wallet", headers=_user_headers(user_id), timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), (dict, list))


def test_wallet_get_missing_user_header_returns_400():
    response = requests.get(f"{BASE_URL}/api/v1/wallet", headers=_admin_headers(), timeout=10)

    assert response.status_code == 400


def test_wallet_get_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/wallet",
        headers={"X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 401


def test_wallet_get_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()

    response = requests.get(
        f"{BASE_URL}/api/v1/wallet",
        headers={"X-Roll-Number": "abc", "X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 400


def test_wallet_add_amount_zero_or_negative_rejected():
    user_id = _get_existing_user_id()

    for amount in (0, -1):
        response = _wallet_add(user_id, amount)
        assert response.status_code == 400


def test_wallet_add_missing_amount_field_rejected():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/wallet/add",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_wallet_add_amount_wrong_type_rejected():
    user_id = _get_existing_user_id()

    response = _wallet_add(user_id, "10")

    assert response.status_code == 400


def test_wallet_add_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/wallet/add",
        headers={"X-User-ID": str(user_id)},
        json={"amount": 1},
        timeout=10,
    )

    assert response.status_code == 401


def test_wallet_pay_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/wallet/pay",
        headers={"X-User-ID": str(user_id)},
        json={"amount": 1},
        timeout=10,
    )

    assert response.status_code == 401


def test_wallet_add_amount_above_100000_rejected():
    user_id = _get_existing_user_id()

    response = _wallet_add(user_id, 100001)

    assert response.status_code == 400


def test_wallet_add_amount_100000_accepted_by_spec():
    user_id = _get_existing_user_id()

    before = _wallet_get(user_id)
    response = _wallet_add(user_id, 100000)
    if response.status_code != 200:
        pytest.fail(f"Expected 200 for add amount=100000 per spec, got {response.status_code}: {response.text}")
    after = _wallet_get(user_id)
    assert after == before + 100000


def test_wallet_add_valid_amount_increases_balance_exactly():
    user_id = _get_existing_user_id()

    before = _wallet_get(user_id)
    response = _wallet_add(user_id, 1)

    assert response.status_code == 200

    after = _wallet_get(user_id)
    assert after == before + 1


def test_wallet_pay_amount_zero_or_negative_rejected():
    user_id = _get_existing_user_id()

    for amount in (0, -10):
        response = _wallet_pay(user_id, amount)
        assert response.status_code == 400


def test_wallet_pay_missing_amount_field_rejected():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/wallet/pay",
        headers=_user_headers(user_id),
        json={},
        timeout=10,
    )

    assert response.status_code == 400


def test_wallet_pay_amount_wrong_type_rejected():
    user_id = _get_existing_user_id()

    response = _wallet_pay(user_id, "1")

    assert response.status_code == 400


def test_wallet_pay_insufficient_balance_rejected():
    user_id = _get_existing_user_id()

    balance = _wallet_get(user_id)
    response = _wallet_pay(user_id, balance + 1)

    assert response.status_code == 400


def test_wallet_pay_exact_amount_deducted_exactly_when_sufficient():
    user_id = _get_existing_user_id()

    balance = _wallet_get(user_id)
    if balance < 1:
        add = _wallet_add(user_id, 1)
        assert add.status_code == 200
        balance = _wallet_get(user_id)

    response = _wallet_pay(user_id, 1)

    assert response.status_code == 200

    after = _wallet_get(user_id)
    assert after == balance - 1


def test_wallet_add_missing_json_body_rejected_with_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/wallet/add",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_wallet_pay_missing_json_body_rejected_with_400():
    user_id = _get_existing_user_id()

    response = requests.post(
        f"{BASE_URL}/api/v1/wallet/pay",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_wallet_pay_entire_balance_deducts_to_zero_when_possible():
    user_id = _get_existing_user_id()

    balance = _wallet_get(user_id)
    if balance < 1:
        add = _wallet_add(user_id, 5)
        assert add.status_code == 200
        balance = _wallet_get(user_id)

    amount = int(balance)
    if amount < 1:
        amount = 1

    before = _wallet_get(user_id)
    pay = _wallet_pay(user_id, amount)
    assert pay.status_code == 200

    after = _wallet_get(user_id)
    assert after == before - amount
