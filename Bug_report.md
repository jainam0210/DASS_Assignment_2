# QuickCart Blackbox Bug Report

Roll Number: 2024101057

## How this file is used
- We will run one testcase file per iteration (14 files total).
- After each run, we document only the bugs observed for that iteration.
- Then we stop so you can commit (1 commit per iteration).

## Bug template (use for each observed issue)
- Iteration: <n>
- Test file: blackbox/tests/<file>.py
- Endpoint tested: <METHOD> <PATH>
- Request payload:
  - URL: http://localhost:8080<PATH>
  - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<if applicable>"}
  - Body: <JSON or None>
- Expected result: <what spec says>
- Actual result observed: <what we saw>
- Notes: <any extra context>

---

## Iteration 1 (Admin Users/Carts)
- Test file: blackbox/tests/test_iteration_1_admin_users_carts.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_1_admin_users_carts.py
- Result summary: 23 passed

### Observed bugs
- None observed when running this iteration alone.

### Follow-up (full-suite run)
- Iteration: 1
  Test file: blackbox/tests/test_iteration_1_admin_users_carts.py
  Endpoint tested: GET /api/v1/admin/users
  Request payload:
    - URL: http://localhost:8080/api/v1/admin/users
    - Headers: {"X-Roll-Number": "2024101057"}
    - Body: None
  Expected result: Any exposed `wallet_balance` and `loyalty_points` should be non-negative for all users.
  Actual result observed: HTTP 200 but at least one user had a negative numeric value (example observed during full-suite run: wallet_balance = -0.21).
  Notes: This appears after running wallet pay flows (Iteration 10). Likely a wallet arithmetic/rounding bug that can drive balances slightly below zero.

---

## Iteration 2 (Admin Orders/Products)
- Test file: blackbox/tests/test_iteration_2_admin_orders_products.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_2_admin_orders_products.py
- Result summary: 20 passed

### Observed bugs
- None (all tests passed).

---

## Iteration 3 (Admin Coupons/Tickets/Addresses)
- Test file: blackbox/tests/test_iteration_3_admin_coupons_tickets_addresses.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_3_admin_coupons_tickets_addresses.py
- Result summary: 1 failed, 21 passed

### Observed bugs
- Iteration: 3
  Test file: blackbox/tests/test_iteration_3_admin_coupons_tickets_addresses.py
  Endpoint tested: GET /api/v1/admin/addresses
  Request payload:
    - URL: http://localhost:8080/api/v1/admin/addresses
    - Headers: {"X-Roll-Number": "2024101057"}
    - Body: None
  Expected result: Every returned address should have pincode exactly 6 digits (spec requirement for addresses).
  Actual result observed: HTTP 200 but at least one returned address had a non-digit pincode value (example observed: "abcdef").
  Notes: This likely indicates missing validation at address creation time (see Iteration 5 POST /api/v1/addresses accepting non-digit pincodes), resulting in invalid data persisted and visible via admin listing.

---

## Iteration 4 (Profile)
- Test file: blackbox/tests/test_iteration_4_profile_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_4_profile_api.py
- Result summary: 1 failed, 22 passed

### Observed bugs
- Iteration: 4
  Test file: blackbox/tests/test_iteration_4_profile_api.py
  Endpoint tested: PUT /api/v1/profile
  Request payload:
    - URL: http://localhost:8080/api/v1/profile
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"name": "Valid Name", "phone": "12345abcde"}
  Expected result: HTTP 400 (phone number must be exactly 10 digits)
  Actual result observed: HTTP 200 (non-digit phone accepted)
  Notes: Spec says "The phone number must be exactly 10 digits"; server appears to validate length but not digit-only.

---

## Iteration 5 (Addresses)
- Test file: blackbox/tests/test_iteration_5_addresses_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_5_addresses_api.py
- Result summary: 6 failed, 21 passed

### Observed bugs
- Iteration: 5
  Test file: blackbox/tests/test_iteration_5_addresses_api.py
  Endpoint tested: POST /api/v1/addresses
  Request payload:
    - URL: http://localhost:8080/api/v1/addresses
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"label": "HOME", "street": "12345", "city": "Hyderabad", "pincode": "abcdef", "is_default": false}
  Expected result: HTTP 400 (pincode must be exactly 6 digits)
  Actual result observed: HTTP 200 (invalid non-digit pincode accepted)
  Notes: Spec says pincode must be exactly 6 digits; server accepted non-numeric pincode.

- Iteration: 5
  Test file: blackbox/tests/test_iteration_5_addresses_api.py
  Endpoint tested: PUT /api/v1/addresses/{address_id}
  Request payload:
    - URL: http://localhost:8080/api/v1/addresses/{address_id}
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"street": "Updated Street ...", "is_default": false}
  Expected result: HTTP 200 and response payload shows updated street (no stale data)
  Actual result observed: HTTP 200 but response payload street remained old value (stale response)
  Notes: Violates doc statement: "When an address is updated, the response must show the new updated data, not the old data."

- Iteration: 5
  Test file: blackbox/tests/test_iteration_5_addresses_api.py
  Endpoint tested: PUT /api/v1/addresses/{address_id}
  Request payload:
    - URL: http://localhost:8080/api/v1/addresses/{address_id}
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"label": "OFFICE", "street": "New Street 12345", "is_default": false} (similar behavior seen for city/pincode)
  Expected result: HTTP 400 (label/city/pincode must be immutable; only street and is_default can change)
  Actual result observed: HTTP 200 (immutable field changes accepted)
  Notes: Observed acceptance for attempts to change label, city, and pincode via PUT.

- Iteration: 5
  Test file: blackbox/tests/test_iteration_5_addresses_api.py
  Endpoint tested: PUT /api/v1/addresses/{address_id}
  Request payload:
    - URL: http://localhost:8080/api/v1/addresses/{address_id}
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"street": "Valid Street 12345", "is_default": "false"}
  Expected result: HTTP 400 (is_default must be a boolean)
  Actual result observed: HTTP 200 (string "false" accepted)
  Notes: Indicates missing strict type validation for `is_default`.

---

## Iteration 6 (Products)
- Test file: blackbox/tests/test_iteration_6_products_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_6_products_api.py
- Result summary: 2 failed, 14 passed

### Observed bugs
- Iteration: 6
  Test file: blackbox/tests/test_iteration_6_products_api.py
  Endpoint tested: GET /api/v1/products and GET /api/v1/admin/products
  Request payload:
    - URL: http://localhost:8080/api/v1/products
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: None
  Expected result: For the same product ID present in both user and admin listings, the price value should match (user listing should reflect admin/database price).
  Actual result observed: For at least one product ID present in both lists, price mismatched (example observed by test: user price 100.0 vs admin price 95.0).
  Notes: This indicates inconsistent pricing data between user-facing products list and admin products list.

- Iteration: 6
  Test file: blackbox/tests/test_iteration_6_products_api.py
  Endpoint tested: GET /api/v1/products/{product_id}
  Request payload:
    - URL: http://localhost:8080/api/v1/products/{inactive_product_id}
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: None
  Expected result: HTTP 404 (inactive products should not be user-accessible)
  Actual result observed: HTTP 200 (inactive product details accessible)
  Notes: Admin endpoint returns inactive products; user endpoints should hide inactive items.

---

## Iteration 7 (Cart)
- Test file: blackbox/tests/test_iteration_7_cart_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_7_cart_api.py
- Result summary: 7 failed, 20 passed

### Observed bugs
- Iteration: 7
  Test file: blackbox/tests/test_iteration_7_cart_api.py
  Endpoint tested: POST /api/v1/cart/add
  Request payload:
    - URL: http://localhost:8080/api/v1/cart/add
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"product_id": "<valid_in_stock_product>", "quantity": 0} (also observed for -1)
  Expected result: HTTP 400 for quantity <= 0
  Actual result observed: HTTP 200 (invalid quantity accepted)
  Notes: Allows adding items to cart with non-positive quantity.

- Iteration: 7
  Test file: blackbox/tests/test_iteration_7_cart_api.py
  Endpoint tested: GET /api/v1/cart
  Request payload:
    - URL: http://localhost:8080/api/v1/cart
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: None
  Expected result: If cart exposes item `subtotal` fields and a cart-level `total`, then total should equal the sum of item subtotals.
  Actual result observed: Total mismatch (example observed by test run: reported total 0.0 vs computed subtotal sum 120.0).
  Notes: Inconsistent cart totals; could lead to incorrect checkout amounts.

- Iteration: 7
  Test file: blackbox/tests/test_iteration_7_cart_api.py
  Endpoint tested: GET /api/v1/cart
  Request payload:
    - URL: http://localhost:8080/api/v1/cart
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: None
  Expected result: Cart total equals sum of all item subtotals, and subtotals should not be negative.
  Actual result observed: With two items in cart, subtotals included an unexpected negative value and total did not match sum (example: total 120.0 vs subtotals [120.0, -126.0]).
  Notes: Strongly suggests subtotal/discount math corruption, or missing inclusion of all items in total.

- Iteration: 7
  Test file: blackbox/tests/test_iteration_7_cart_api.py
  Endpoint tested: POST /api/v1/cart/update
  Request payload:
    - URL: http://localhost:8080/api/v1/cart/update
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"product_id": "<valid_product_not_in_cart>", "quantity": 1}
  Expected result: HTTP 404 when trying to update quantity for a product not present in the cart
  Actual result observed: HTTP 200
  Notes: Indicates the update endpoint does not validate membership of product in cart.

- Iteration: 7
  Test file: blackbox/tests/test_iteration_7_cart_api.py
  Endpoint tested: POST /api/v1/cart/add
  Request payload:
    - URL: http://localhost:8080/api/v1/cart/add
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"quantity": 1} (product_id omitted)
  Expected result: HTTP 400 when required field `product_id` is missing
  Actual result observed: HTTP 404
  Notes: Missing required fields should be a validation error (400), not a route-not-found.

- Iteration: 7
  Test file: blackbox/tests/test_iteration_7_cart_api.py
  Endpoint tested: POST /api/v1/cart/update
  Request payload:
    - URL: http://localhost:8080/api/v1/cart/update
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"quantity": 1} (product_id omitted)
  Expected result: HTTP 400 when required field `product_id` is missing
  Actual result observed: HTTP 200
  Notes: Endpoint appears to accept an invalid update payload.

- Iteration: 7
  Test file: blackbox/tests/test_iteration_7_cart_api.py
  Endpoint tested: POST /api/v1/cart/remove
  Request payload:
    - URL: http://localhost:8080/api/v1/cart/remove
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {} (product_id omitted)
  Expected result: HTTP 400 when required field `product_id` is missing
  Actual result observed: HTTP 404
  Notes: Missing required fields should be a validation error (400), not a route-not-found.

---

## Iteration 8 (Coupons apply/remove)
- Test file: blackbox/tests/test_iteration_8_coupons_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_8_coupons_api.py
- Result summary: 9 passed

### Notes / Follow-up validation
- Earlier run had 1 skipped test due to test-data constraints (no coupon found that both met cart constraints and returned 200 for apply). This was not treated as a product bug.
- Strengthened tests to make coupon validation deterministic and conclusive by:
  - Building a cart that meets the chosen coupon's `min_cart_value`.
  - Verifying discount calculation for `FIXED` and `PERCENT` coupons, including `max_discount` cap.
  - Verifying `min_cart_value` enforcement (apply must fail when below minimum).

### Observed bugs
- None (all executed tests passed).

---

## Iteration 9 (Checkout)
- Test file: blackbox/tests/test_iteration_9_checkout_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_9_checkout_api.py
- Result summary: 1 failed, 5 passed

### Observed bugs
- Iteration: 9
  Test file: blackbox/tests/test_iteration_9_checkout_api.py
  Endpoint tested: POST /api/v1/checkout
  Request payload:
    - URL: http://localhost:8080/api/v1/checkout
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"payment_method": "COD"}
  Expected result: HTTP 400 when order total > 5000 (COD not allowed above 5000)
  Actual result observed: HTTP 200 even when cart was constructed to exceed 5000
  Notes: Violates spec constraint: "COD is not allowed if the order total is more than 5000".

---

## Iteration 10 (Wallet)
- Test file: blackbox/tests/test_iteration_10_wallet_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_10_wallet_api.py
- Result summary: 2 failed, 18 passed

### Observed bugs
- Iteration: 10
  Test file: blackbox/tests/test_iteration_10_wallet_api.py
  Endpoint tested: POST /api/v1/wallet/pay
  Request payload:
    - URL: http://localhost:8080/api/v1/wallet/pay
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"amount": 1}
  Expected result: HTTP 200 and wallet balance decreases by exactly 1 ("exact amount requested is deducted")
  Actual result observed: HTTP 200 but wallet balance decreased by a different amount (example observed: before 86.59, after 84.99; deducted 1.60)
  Notes: Appears to over-deduct compared to requested amount; not just floating-point precision (difference is large).

- Iteration: 10
  Test file: blackbox/tests/test_iteration_10_wallet_api.py
  Endpoint tested: POST /api/v1/wallet/pay
  Request payload:
    - URL: http://localhost:8080/api/v1/wallet/pay
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"amount": "<entire_integer_part_of_current_balance>"}
  Expected result: HTTP 200 and wallet balance decreases by exactly the amount paid (should not go negative, should reconcile exactly)
  Actual result observed: HTTP 200 but post-pay balance does not match `before - amount` (example observed: before 100099.99, amount 100099, after 0.39)
  Notes: Indicates wallet arithmetic/rounding inconsistencies and/or an extra adjustment being applied.

---

## Iteration 11 (Loyalty)
- Test file: blackbox/tests/test_iteration_11_loyalty_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_11_loyalty_api.py
- Result summary: 1 failed, 4 passed

### Observed bugs
- Iteration: 11
  Test file: blackbox/tests/test_iteration_11_loyalty_api.py
  Endpoint tested: POST /api/v1/loyalty/redeem
  Request payload:
    - URL: http://localhost:8080/api/v1/loyalty/redeem
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"amount": 1}
  Expected result: HTTP 200 when user has >= 1 loyalty point; points decrease by exactly 1
  Actual result observed: HTTP 400 with error {"error":"Points must be >= 1"} even when user has points (example observed during validation: user points 448)
  Notes: Misleading validation error; redeem appears broken even for valid amount and sufficient points.

---

## Iteration 12 (Orders)
- Test file: blackbox/tests/test_iteration_12_orders_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_12_orders_api.py
- Result summary: 5 failed, 10 passed

### Notes
- Strengthened invoice validation to accept schema variants (e.g., `gst_amount`, `total_amount`) and validate GST math deterministically.

### Observed bugs
- Iteration: 12
  Test file: blackbox/tests/test_iteration_12_orders_api.py
  Endpoint tested: GET /api/v1/orders/{order_id}/invoice
  Request payload:
    - URL: http://localhost:8080/api/v1/orders/{order_id}/invoice
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: None
  Expected result: Invoice shows subtotal (pre-tax), GST amount = 5% of subtotal, and total = subtotal + GST
  Actual result observed: Invoice totals are internally consistent but GST percentage is wrong (example observed: subtotal 120.0, gst_amount 12.3; expected GST 6.0)
  Notes: Violates spec: "GST is 5 percent and is added only once.".

- Iteration: 12
  Test file: blackbox/tests/test_iteration_12_orders_api.py
  Endpoint tested: GET /api/v1/orders/{order_id}
  Request payload:
    - URL: http://localhost:8080/api/v1/orders/{bad_id}
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: None
  Expected result: HTTP 400 for malformed/invalid order_id formats (examples: "abc", "1.5", "-1", "0")
  Actual result observed: HTTP 404
  Notes: Endpoint appears to treat malformed IDs as missing resources instead of rejecting invalid input.

---

## Iteration 13 (Reviews)
- Test file: blackbox/tests/test_iteration_13_reviews_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_13_reviews_api.py
- Result summary: 4 failed, 13 passed

### Notes
- Added additional review validation testcases (missing body, rating=null, more out-of-range ratings, header validation, boundary-valid inputs, and stricter average rating validation).

### Failing tests (4)
- test_reviews_post_rating_out_of_range_rejected
- test_reviews_post_rating_more_out_of_range_values_rejected
- test_reviews_post_missing_fields_rejected
- test_reviews_post_null_rating_rejected


### Observed bugs
- Iteration: 13
  Test file: blackbox/tests/test_iteration_13_reviews_api.py
  Endpoint tested: POST /api/v1/products/{product_id}/reviews
  Request payload:
    - URL: http://localhost:8080/api/v1/products/{product_id}/reviews
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"rating": 0, "comment": "ok"} (also observed for rating 6, -1, 999)
  Expected result: HTTP 400 for rating outside [1, 5]
  Actual result observed: HTTP 200 (out-of-range ratings accepted)
  Notes: Violates spec: "A review rating must be between 1 and 5.".

- Iteration: 13
  Test file: blackbox/tests/test_iteration_13_reviews_api.py
  Endpoint tested: POST /api/v1/products/{product_id}/reviews
  Request payload:
    - URL: http://localhost:8080/api/v1/products/{product_id}/reviews
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"comment": "ok"} (rating omitted)
  Expected result: HTTP 400 when required field `rating` is missing
  Actual result observed: HTTP 200 (review accepted without rating)
  Notes: Missing `comment` is correctly rejected with HTTP 400, but missing `rating` is accepted (bug). Rating must be between 1 and 5, implying rating is required.

- Iteration: 13
  Test file: blackbox/tests/test_iteration_13_reviews_api.py
  Endpoint tested: POST /api/v1/products/{product_id}/reviews
  Request payload:
    - URL: http://localhost:8080/api/v1/products/{product_id}/reviews
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"rating": null, "comment": "ok"}
  Expected result: HTTP 400 when `rating` is null / not a valid integer in [1, 5]
  Actual result observed: HTTP 200 (review accepted with null rating)
  Notes: Violates spec: "A review rating must be between 1 and 5.".

---

## Iteration 14 (Support Tickets)
- Test file: blackbox/tests/test_iteration_14_support_tickets_api.py
- Run command: /home/jainam-modi/Desktop/DASS/Assignments/A2/DASS_Assignment_2/.venv/bin/python -m pytest -q blackbox/tests/test_iteration_14_support_tickets_api.py
- Result summary: 1 failed, 25 passed

### Observed bugs
- Iteration: 14
  Test file: blackbox/tests/test_iteration_14_support_tickets_api.py
  Endpoint tested: POST /api/v1/support/tickets
  Request payload:
    - URL: http://localhost:8080/api/v1/support/tickets
    - Headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}
    - Body: {"subject": "<100_chars>", "message": "M"}
  Expected result: HTTP 200 when subject length is exactly 100 (boundary acceptance)
  Actual result observed: HTTP 400
  Notes: Indicates subject length boundary is implemented too strictly (likely max < 100).
