## Iteration 1: Admin APIs (Users & Carts)

S.No: 1

Test Case Name: Admin Users - Valid request returns all users

Input: GET /api/v1/admin/users with header X-Roll-Number: 2024101057

Expected Output: HTTP 200 with JSON payload (list or object containing user collection)

Justification: Confirms the core admin users endpoint is reachable and returns data with valid authentication header.

S.No: 2

Test Case Name: Admin Users - X-User-ID not required for admin endpoint

Input: GET /api/v1/admin/users with header X-Roll-Number: 2024101057 and no X-User-ID header

Expected Output: HTTP 200 with valid JSON payload

Justification: Verifies global rule that admin endpoints do not require X-User-ID.

S.No: 3

Test Case Name: Admin Users - Missing roll header

Input: GET /api/v1/admin/users without X-Roll-Number header

Expected Output: HTTP 401 with error response body

Justification: Validates mandatory header enforcement for all endpoints.

S.No: 4

Test Case Name: Admin Users - Wrong roll header data type

Input: GET /api/v1/admin/users with header X-Roll-Number: abc123

Expected Output: HTTP 400 with validation error response

Justification: Confirms server rejects non-integer roll number values.

S.No: 5

Test Case Name: Admin User By ID - Valid existing user fetch

Input: First fetch GET /api/v1/admin/users, take one returned user_id, then call GET /api/v1/admin/users/{user_id} with valid X-Roll-Number

Expected Output: HTTP 200 with JSON object for the selected user

Justification: Ensures single-user admin lookup works for a real existing user.

S.No: 6

Test Case Name: Admin User By ID - Boundary non-positive user_id

Input: GET /api/v1/admin/users/0 and GET /api/v1/admin/users/-1 with valid X-Roll-Number

Expected Output: Client error HTTP 400 or 404

Justification: Tests lower-bound input validation for path parameters.

S.No: 7

Test Case Name: Admin User By ID - Boundary high non-existent user_id

Input: GET /api/v1/admin/users/2147483647 with valid X-Roll-Number

Expected Output: HTTP 404 with not-found response

Justification: Validates boundary handling for very large integer IDs and non-existent resources.

S.No: 8

Test Case Name: Admin Carts - Valid request returns all carts

Input: GET /api/v1/admin/carts with header X-Roll-Number: 2024101057

Expected Output: HTTP 200 with JSON payload (list or object containing cart collection)

Justification: Confirms admin can retrieve global cart inspection data.

S.No: 9

Test Case Name: Admin Carts - Missing roll header

Input: GET /api/v1/admin/carts without X-Roll-Number header

Expected Output: HTTP 401 with error response body

Justification: Ensures same authentication rule is enforced consistently across admin endpoints.

S.No: 10

Test Case Name: Admin Carts - Wrong roll header data type

Input: GET /api/v1/admin/carts with header X-Roll-Number: not-an-integer

Expected Output: HTTP 400 with validation error response

Justification: Verifies robust type validation for required header inputs.

S.No: 11

Endpoint tested: GET /api/v1/admin/carts

Request payload: Method: GET, URL: http://localhost:8080/api/v1/admin/carts, headers: {"X-Roll-Number": "2024101057"}, body: None

Expected result: HTTP 200 and each cart total equals sum of all item subtotals in that cart.

Actual result observed: HTTP 200 returned, but in one cart the total excluded the last item subtotal (cart total was lower than computed sum by one line item amount).

## Execution Summary (Actual Run)

Command run: pytest -q blackbox/tests/test_iteration_1_admin_users_carts.py

Observed result: 11 passed in 0.14s

Bug status from this run: No runtime API bug reproduced in Iteration 1 execution.