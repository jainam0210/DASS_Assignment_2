## Iteration 8: Coupons APIs (apply/remove)

S.No: 85

Test Case Name: Coupon apply - Missing X-User-ID header

Input: POST /api/v1/coupon/apply with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Validates user-scoped endpoint requires X-User-ID.

S.No: 86

Test Case Name: Coupon apply - Missing X-Roll-Number header

Input: POST /api/v1/coupon/apply with only X-User-ID header

Expected Output: HTTP 401

Justification: Validates global authentication requirement.

S.No: 87

Test Case Name: Coupon apply - Missing coupon_code field

Input: POST /api/v1/coupon/apply with empty JSON body {}

Expected Output: HTTP 400

Justification: Ensures request payload validation is enforced.

S.No: 88

Test Case Name: Coupon apply - Wrong coupon_code type rejected

Input: POST /api/v1/coupon/apply with body {coupon_code: 12345}

Expected Output: HTTP 400

Justification: Validates strict type checking for coupon code.

S.No: 89

Test Case Name: Coupon apply - Expired coupon rejected (data-driven)

Input: Add one item to cart; choose an expired coupon from GET /api/v1/admin/coupons; POST /api/v1/coupon/apply

Expected Output: HTTP 400

Justification: Validates “coupon must not be expired” rule.

S.No: 90

Test Case Name: Coupon apply + remove - Apply succeeds for an applicable coupon and remove succeeds

Input: Add one item to cart; choose a non-expired coupon (or any coupon if flag missing); POST apply; then POST /api/v1/coupon/remove

Expected Output: Apply HTTP 200 (only for applicable coupon meeting rules); Remove HTTP 200/204

Justification: Validates basic apply/remove flow end-to-end.

S.No: 91

Endpoint tested: POST /api/v1/coupon/apply

Request payload: Method: POST, URL: http://localhost:8080/api/v1/coupon/apply, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"coupon_code": "<code>"}

Expected result: Coupon applies only if not expired and cart meets coupon rules; otherwise returns 400.

Actual result observed: Not executed (per current approach).