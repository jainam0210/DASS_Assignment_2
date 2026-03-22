## Iteration 10: Wallet APIs (GET/add/pay)

S.No: 99

Test Case Name: Wallet GET - Valid request returns wallet info

Input: GET /api/v1/wallet with headers X-Roll-Number: 2024101057 and valid X-User-ID

Expected Output: HTTP 200 with wallet JSON payload (contains balance)

Justification: Verifies wallet view works for a user.

S.No: 100

Test Case Name: Wallet GET - Missing X-User-ID header

Input: GET /api/v1/wallet with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Confirms user-scoped enforcement of X-User-ID.

S.No: 101

Test Case Name: Wallet POST add - Amount 0 / negative rejected

Input: POST /api/v1/wallet/add with amount 0 and -1

Expected Output: HTTP 400

Justification: Validates lower-bound constraint (amount must be > 0).

S.No: 102

Test Case Name: Wallet POST add - Amount > 100000 rejected

Input: POST /api/v1/wallet/add with amount 100001

Expected Output: HTTP 400

Justification: Validates upper-bound constraint (amount at most 100000).

S.No: 103

Test Case Name: Wallet POST add - Valid amount increases balance exactly

Input: GET wallet balance, POST add {amount: 1}, GET wallet balance again

Expected Output: HTTP 200 and balance increases by exactly 1

Justification: Confirms correct accounting (no extra amount added).

S.No: 104

Test Case Name: Wallet POST pay - Amount 0 / negative rejected

Input: POST /api/v1/wallet/pay with amount 0 and -10

Expected Output: HTTP 400

Justification: Validates lower-bound constraint for payment amount.

S.No: 105

Test Case Name: Wallet POST pay - Insufficient balance rejected

Input: POST /api/v1/wallet/pay with amount = (current balance + 1)

Expected Output: HTTP 400

Justification: Confirms payment is rejected when balance is not enough.

S.No: 106

Test Case Name: Wallet POST pay - Exact amount deducted exactly

Input: Ensure balance >= 1; POST /api/v1/wallet/pay {amount: 1}; compare balance before/after

Expected Output: HTTP 200 and balance decreases by exactly 1

Justification: Validates “exact amount requested is deducted; no extra taken”.

S.No: 107

Endpoint tested: POST /api/v1/wallet/pay

Request payload: Method: POST, URL: http://localhost:8080/api/v1/wallet/pay, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"amount": 1}

Expected result: Succeeds only if wallet has enough balance; deducts exactly requested amount.

Actual result observed: Not executed (per current approach).