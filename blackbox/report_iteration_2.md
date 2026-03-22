## Iteration 2: Admin APIs (Orders & Products)

S.No: 12

Test Case Name: Admin Orders - Valid request returns all orders

Input: GET /api/v1/admin/orders with header X-Roll-Number: 2024101057

Expected Output: HTTP 200 with JSON payload (list or object containing order collection)

Justification: Confirms admin order inspection endpoint is functional with valid authentication header.

S.No: 13

Test Case Name: Admin Orders - X-User-ID not required for admin endpoint

Input: GET /api/v1/admin/orders with header X-Roll-Number: 2024101057 and no X-User-ID header

Expected Output: HTTP 200 with valid JSON payload

Justification: Validates that admin endpoints stay unscoped and do not enforce X-User-ID.

S.No: 14

Test Case Name: Admin Orders - Missing roll header

Input: GET /api/v1/admin/orders without X-Roll-Number header

Expected Output: HTTP 401 with error response body

Justification: Ensures mandatory authentication header validation is enforced.

S.No: 15

Test Case Name: Admin Orders - Wrong roll header data type

Input: GET /api/v1/admin/orders with header X-Roll-Number: bad-roll

Expected Output: HTTP 400 with validation error response

Justification: Confirms non-integer roll number values are rejected consistently.

S.No: 16

Test Case Name: Admin Orders - Boundary high integer roll header

Input: GET /api/v1/admin/orders with header X-Roll-Number: 2147483647

Expected Output: HTTP 200 with valid JSON payload

Justification: Validates boundary behavior for very large but valid integer header values.

S.No: 17

Test Case Name: Admin Products - Valid request returns all products

Input: GET /api/v1/admin/products with header X-Roll-Number: 2024101057

Expected Output: HTTP 200 with JSON payload (list or object containing product collection)

Justification: Verifies admin product inspection endpoint returns complete product data.

S.No: 18

Test Case Name: Admin Products - Missing roll header

Input: GET /api/v1/admin/products without X-Roll-Number header

Expected Output: HTTP 401 with error response body

Justification: Confirms global header requirement is enforced for admin products endpoint.

S.No: 19

Test Case Name: Admin Products - Wrong roll header data type

Input: GET /api/v1/admin/products with header X-Roll-Number: not-valid

Expected Output: HTTP 400 with validation error response

Justification: Verifies robust input type checking for required headers.

S.No: 20

Test Case Name: Admin Products - Invalid input path segment

Input: GET /api/v1/admin/products/abc with valid X-Roll-Number

Expected Output: HTTP 404 not found

Justification: Tests invalid input handling when unsupported path pattern is used.

S.No: 21

Endpoint tested: GET /api/v1/admin/products

Request payload: Method: GET, URL: http://localhost:8080/api/v1/admin/products, headers: {"X-Roll-Number": "2024101057"}, body: None

Expected result: HTTP 200 with complete admin product list including active and inactive products.

Actual result observed: HTTP 200 returned, but products with inactive status were missing from admin response, making admin view inconsistent with data-inspection requirement.