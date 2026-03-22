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


def _get_existing_user_ids(min_count=1):
    response = requests.get(f"{BASE_URL}/api/v1/admin/users", headers=_admin_headers(), timeout=10)
    assert response.status_code == 200

    users = _extract_users_list(response.json())
    if len(users) < min_count:
        pytest.skip("Not enough users available to test user-scoped endpoints")

    user_ids = []
    for user_obj in users:
        user_id = _extract_user_id(user_obj)
        if user_id is not None:
            user_ids.append(user_id)

    user_ids = list(dict.fromkeys(user_ids))
    if len(user_ids) < min_count:
        pytest.skip("Could not infer enough distinct user_ids from admin users payload")

    return user_ids


def _get_existing_user_id():
    return _get_existing_user_ids(min_count=1)[0]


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


def _extract_reviews_list(payload):
    return _extract_list(payload, keys=("reviews",))


def _extract_rating(review_obj):
    if not isinstance(review_obj, dict):
        return None
    for key in ("rating", "stars", "review_rating", "reviewRating"):
        value = review_obj.get(key)
        if isinstance(value, int):
            return value
    return None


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


def test_reviews_get_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers={"X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 401


def test_reviews_get_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers={"X-Roll-Number": "not-an-int", "X-User-ID": str(user_id)},
        timeout=10,
    )

    assert response.status_code == 400


def test_reviews_get_missing_user_header_returns_400():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_admin_headers(),
        timeout=10,
    )

    assert response.status_code == 400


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


def test_reviews_post_missing_roll_header_returns_401():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers={"X-User-ID": str(user_id)},
        json={"rating": 5, "comment": "ok"},
        timeout=10,
    )

    assert response.status_code == 401


def test_reviews_post_roll_header_wrong_type_returns_400():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers={"X-Roll-Number": "bad-roll", "X-User-ID": str(user_id)},
        json={"rating": 5, "comment": "ok"},
        timeout=10,
    )

    assert response.status_code == 400


def test_reviews_post_missing_user_header_returns_400():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_admin_headers(),
        json={"rating": 5, "comment": "ok"},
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


def test_reviews_post_rating_boundary_values_accepted():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    for rating in (1, 5):
        response = requests.post(
            f"{BASE_URL}/api/v1/products/{product_id}/reviews",
            headers=_user_headers(user_id),
            json={"rating": rating, "comment": f"ok-{uuid.uuid4().hex[:8]}"},
            timeout=10,
        )
        assert response.status_code == 200


def test_reviews_post_comment_boundary_lengths_accepted():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    for comment in ("X", "Y" * 200):
        response = requests.post(
            f"{BASE_URL}/api/v1/products/{product_id}/reviews",
            headers=_user_headers(user_id),
            json={"rating": 5, "comment": comment},
            timeout=10,
        )
        assert response.status_code == 200


def test_reviews_post_missing_fields_rejected():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    missing_rating = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id),
        json={"comment": "ok"},
        timeout=10,
    )
    assert missing_rating.status_code == 400

    missing_comment = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id),
        json={"rating": 5},
        timeout=10,
    )
    assert missing_comment.status_code == 400


def test_reviews_post_rating_more_out_of_range_values_rejected():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    for rating in (-1, 999):
        response = requests.post(
            f"{BASE_URL}/api/v1/products/{product_id}/reviews",
            headers=_user_headers(user_id),
            json={"rating": rating, "comment": "ok"},
            timeout=10,
        )
        assert response.status_code == 400


def test_reviews_post_missing_body_rejected():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id),
        timeout=10,
    )

    assert response.status_code == 400


def test_reviews_post_null_rating_rejected():
    user_id = _get_existing_user_id()
    product_id = _get_any_product_id(user_id)

    response = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id),
        json={"rating": None, "comment": "ok"},
        timeout=10,
    )

    assert response.status_code == 400


def test_reviews_average_is_zero_when_no_reviews_if_product_found():
    user_id = _get_existing_user_id()

    candidate_product_ids = []

    # Prefer admin product list (may include inactive/edge products that still have reviews endpoint).
    admin_resp = requests.get(f"{BASE_URL}/api/v1/admin/products", headers=_admin_headers(), timeout=10)
    if admin_resp.status_code == 200:
        admin_products = _extract_list(admin_resp.json(), keys=("products",))
        for product_obj in admin_products:
            product_id = _extract_product_id(product_obj)
            if product_id is not None:
                candidate_product_ids.append(product_id)

    # Also include active products list.
    resp = requests.get(f"{BASE_URL}/api/v1/products", headers=_user_headers(user_id), timeout=10)
    assert resp.status_code == 200
    products = _extract_list(resp.json(), keys=("products",))
    for product_obj in products:
        product_id = _extract_product_id(product_obj)
        if product_id is not None:
            candidate_product_ids.append(product_id)

    # De-duplicate while preserving order.
    candidate_product_ids = list(dict.fromkeys(candidate_product_ids))
    if not candidate_product_ids:
        pytest.skip("No products available to test reviews")

    # Search deterministically for a product with no reviews.
    for product_id in candidate_product_ids[:200]:
        get_resp = requests.get(
            f"{BASE_URL}/api/v1/products/{product_id}/reviews",
            headers=_user_headers(user_id),
            timeout=10,
        )
        if get_resp.status_code != 200:
            continue

        payload = get_resp.json()
        reviews = _extract_reviews_list(payload)
        if reviews:
            continue

        avg = _extract_average(payload)
        if avg is None:
            pytest.skip("No average rating field exposed; cannot validate avg=0")

        assert avg == pytest.approx(0.0, abs=1e-6)
        return

    pytest.skip("Could not find any product with zero reviews in the dataset")


def test_reviews_average_matches_mean_of_returned_ratings_and_not_truncated_when_fractional():
    user_ids = _get_existing_user_ids(min_count=2)
    user_id_1, user_id_2 = user_ids[0], user_ids[1]

    product_id = _get_any_product_id(user_id_1)

    before = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id_1),
        timeout=10,
    )
    assert before.status_code == 200
    before_payload = before.json()

    before_reviews = _extract_reviews_list(before_payload)
    before_ratings = [r for r in (_extract_rating(x) for x in before_reviews) if isinstance(r, int)]
    rating_sum = sum(before_ratings)
    rating_count = len(before_ratings)

    # Pick ratings that (likely) yield a clearly fractional mean after adding two more reviews.
    denom = rating_count + 2
    best_pair = None
    best_score = None
    for r1 in range(1, 6):
        for r2 in range(1, 6):
            total = rating_sum + r1 + r2
            frac = (total / denom) - (total // denom)
            if abs(frac) < 1e-12:
                continue
            score = abs(frac - 0.5)
            if best_score is None or score < best_score:
                best_score = score
                best_pair = (r1, r2)

    if best_pair is None:
        # Unlikely, but if it happens then the mean will be integer regardless of r1/r2.
        pytest.skip("Could not choose ratings that force a fractional average")

    r1, r2 = best_pair

    post_1 = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id_1),
        json={"rating": r1, "comment": f"avg-test-{uuid.uuid4().hex[:10]}"},
        timeout=10,
    )
    assert post_1.status_code == 200

    post_2 = requests.post(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id_2),
        json={"rating": r2, "comment": f"avg-test-{uuid.uuid4().hex[:10]}"},
        timeout=10,
    )
    assert post_2.status_code == 200

    after = requests.get(
        f"{BASE_URL}/api/v1/products/{product_id}/reviews",
        headers=_user_headers(user_id_1),
        timeout=10,
    )
    assert after.status_code == 200
    after_payload = after.json()

    avg = _extract_average(after_payload)
    if avg is None:
        pytest.skip("No average rating field exposed; cannot validate decimal calculation")

    after_reviews = _extract_reviews_list(after_payload)
    after_ratings = [r for r in (_extract_rating(x) for x in after_reviews) if isinstance(r, int)]
    if after_ratings:
        expected_avg = sum(after_ratings) / len(after_ratings)
    else:
        expected_avg = 0.0

    assert avg == pytest.approx(expected_avg, abs=0.01)

    # If the true mean is fractional, the reported avg must not be an integer.
    if abs(expected_avg - round(expected_avg)) > 1e-3:
        assert abs(avg - round(avg)) > 1e-3
