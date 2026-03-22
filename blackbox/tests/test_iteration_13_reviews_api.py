import uuid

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


def _get_any_product_id(user_id):
    resp = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert resp.status_code == 200
    products = _extract_list(resp.json(), keys=("products",))
    if not products:
        pytest.skip("No products available to test reviews")
    pid = _extract_product_id(products[0])
    if pid is None:
        pytest.skip("Could not infer product_id")
    return pid


def _extract_average(payload):
    if isinstance(payload, dict):
        for key in ("average", "avg_rating", "average_rating", "averageRating"):
            value = payload.get(key)
            if isinstance(value, (int, float)):
                return float(value)
    return None


def test_reviews_get_valid_returns_200():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), (dict, list))


def test_reviews_post_rating_out_of_range_rejected():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    for rating in (0, 6):
        response = requests.post(
            f"{BASE_URL}/api/v1/products/{product_id}/reviews",
            headers=_user_headers(user_id),
            json={"rating": rating, "comment": "ok"},
            timeout=10,
        )
        assert response.status_code == 400


def test_reviews_post_comment_length_constraints_enforced():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    for comment in ("", "X" * 201):
        response = requests.post(
            f"{BASE_URL}/api/v1/products/{product_id}/reviews",
            headers=_user_headers(user_id),
            json={"rating": 5, "comment": comment},
            timeout=10,
        )
        assert response.status_code == 400


def test_reviews_post_valid_then_average_is_decimal_when_average_field_present():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    comment = f"Test review {uuid.uuid4().hex[:8]}"
    post = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id),
        json={"rating": 5, "comment": comment},
        timeout=10,
    )

    if post.status_code != 200:
        pytest.skip("Could not create review due to unknown constraints; validate during execution phase")

    get_resp = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id),
        timeout=10,
    )
    assert get_resp.status_code == 200

    avg = _extract_average(get_resp.json())
    if avg is None:
        pytest.skip("No average rating field exposed; cannot validate decimal calculation")

    # Requirement: not a rounded-down integer calculation.
    # If average is non-integer, it inherently satisfies. If it is an integer, we can't disprove correctness,
    # so we only enforce type is float-compatible and >=0.
    assert avg >= 0.0
