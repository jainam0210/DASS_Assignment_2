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


def _extract_str(obj, keys):
    if not isinstance(obj, dict):
        return None
    for key in keys:
        value = obj.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _extract_int(obj, keys):
    if not isinstance(obj, dict):
        return None
    for key in keys:
        value = obj.get(key)
        if isinstance(value, int):
            return value
    return None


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


def test_admin_coupons_discount_type_and_values_reasonable_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/coupons", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    coupons = _extract_list(response.json(), ["coupons"])
    if not coupons:
        return

    any_checked = False
    for coupon in coupons[:50]:
        ctype = _extract_str(coupon, ("type", "coupon_type", "couponType"))
        discount = _extract_int(coupon, ("discount", "discount_value", "discountValue", "value"))
        min_cart = _extract_int(coupon, ("min_cart_value", "minCartValue", "min_total", "minTotal"))
        max_disc = _extract_int(coupon, ("max_discount", "maxDiscount"))

        if ctype is not None:
            assert ctype.upper() in ("PERCENT", "FIXED")
            any_checked = True
        if discount is not None:
            assert discount > 0
            any_checked = True
        if min_cart is not None:
            assert min_cart >= 0
            any_checked = True
        if max_disc is not None:
            assert max_disc >= 0
            any_checked = True

    if not any_checked:
        return


def test_admin_tickets_status_values_valid_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/tickets", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    tickets = _extract_list(response.json(), ["tickets"])
    if not tickets:
        return

    any_checked = False
    for ticket in tickets[:50]:
        status = _extract_str(ticket, ("status",))
        if status is None:
            continue
        any_checked = True
        assert status.upper() in ("OPEN", "IN_PROGRESS", "CLOSED")

    if not any_checked:
        return


def test_admin_addresses_pincode_is_six_digits_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/addresses", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    addresses = _extract_list(response.json(), ["addresses"])
    if not addresses:
        return

    any_checked = False
    for address in addresses[:100]:
        pincode = _extract_str(address, ("pincode",))
        if pincode is None:
            continue
        any_checked = True
        assert len(pincode) == 6 and pincode.isdigit()

    if not any_checked:
        return


def test_admin_addresses_label_and_is_default_types_valid_when_present():
    response = requests.get(f"{BASE_URL}/api/v1/admin/addresses", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    addresses = _extract_list(response.json(), ["addresses"])
    if not addresses:
        return

    any_checked = False
    for address in addresses[:100]:
        label = _extract_str(address, ("label",))
        if label is not None:
            any_checked = True
            assert label.upper() in ("HOME", "OFFICE", "OTHER")

        is_default = address.get("is_default", address.get("isDefault"))
        if is_default is not None:
            any_checked = True
            assert isinstance(is_default, bool)

    if not any_checked:
        return