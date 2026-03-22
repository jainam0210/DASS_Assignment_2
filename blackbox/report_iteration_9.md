## Iteration 9: Checkout API (POST /checkout)

S.No: 92

Test Case Name: Checkout - Missing X-User-ID header

Input: POST /api/v1/checkout with only X-Roll-Number header and body {payment_method: CARD}

Expected Output: HTTP 400

Justification: Validates user-scoped checkout requires user identity.

S.No: 93

Test Case Name: Checkout - Missing X-Roll-Number header

Input: POST /api/v1/checkout with only X-User-ID header and body {payment_method: CARD}

Expected Output: HTTP 401

Justification: Validates global authentication enforcement.

S.No: 94

Test Case Name: Checkout - Invalid payment_method rejected

Input: POST /api/v1/checkout with body {payment_method: PAYPAL}

Expected Output: HTTP 400

Justification: Ensures only COD/WALLET/CARD are accepted.

S.No: 95

Test Case Name: Checkout - Empty cart rejected

Input: Clear cart; POST /api/v1/checkout with payment_method CARD

Expected Output: HTTP 400

Justification: Validates “cart must not be empty” rule.

S.No: 96

Test Case Name: Checkout - CARD payment succeeds and payment status PAID (when checkout succeeds)

Input: Add at least one item to cart; POST /api/v1/checkout with payment_method CARD

Expected Output: HTTP 200; payment_status is PAID

Justification: Validates card checkout success and correct payment status initialization.

S.No: 97

Test Case Name: Checkout - COD not allowed when total > 5000 (data-driven)

Input: Construct cart total > 5000 (using admin products for stock/price); POST /api/v1/checkout with payment_method COD

Expected Output: HTTP 400

Justification: Validates COD limit rule.

S.No: 98

Endpoint tested: POST /api/v1/checkout

Request payload: Method: POST, URL: http://localhost:8080/api/v1/checkout, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"payment_method": "CARD"}

Expected result: Non-empty cart checkout succeeds; payment status depends on method (CARD => PAID, COD/WALLET => PENDING).

Actual result observed: Not executed (per current approach).