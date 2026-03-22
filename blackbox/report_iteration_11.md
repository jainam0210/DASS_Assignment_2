## Iteration 11: Loyalty APIs (GET/redeem)

S.No: 108

Test Case Name: Loyalty GET - Valid request returns points info

Input: GET /api/v1/loyalty with headers X-Roll-Number: 2024101057 and valid X-User-ID

Expected Output: HTTP 200 with JSON payload containing loyalty points

Justification: Verifies loyalty view works.

S.No: 109

Test Case Name: Loyalty GET - Missing X-User-ID header

Input: GET /api/v1/loyalty with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Confirms user-scoped endpoint enforces X-User-ID.

S.No: 110

Test Case Name: Loyalty redeem - Amount < 1 rejected

Input: POST /api/v1/loyalty/redeem with amount 0 and -1

Expected Output: HTTP 400

Justification: Validates minimum redeem amount constraint.

S.No: 111

Test Case Name: Loyalty redeem - Redeeming more than available points rejected

Input: GET current points; POST redeem with amount = points + 1

Expected Output: HTTP 400

Justification: Ensures user must have enough points.

S.No: 112

Test Case Name: Loyalty redeem - Valid redeem decreases points exactly

Input: If points >= 1, POST redeem {amount: 1} and compare points before/after

Expected Output: HTTP 200 and points decrease by exactly 1

Justification: Validates correct points accounting for redemption.

S.No: 113

Endpoint tested: POST /api/v1/loyalty/redeem

Request payload: Method: POST, URL: http://localhost:8080/api/v1/loyalty/redeem, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"amount": 1}

Expected result: Redeem succeeds only when user has enough points; amount must be at least 1.

Actual result observed: Not executed (per current approach).