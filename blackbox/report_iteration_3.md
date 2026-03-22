## Iteration 3: Admin APIs (Coupons, Tickets, Addresses)

S.No: 22

Test Case Name: Admin Coupons - Valid request returns all coupons

Input: GET /api/v1/admin/coupons with header X-Roll-Number: 2024101057

Expected Output: HTTP 200 with JSON payload (list or object containing coupon collection)

Justification: Confirms admin coupon inspection endpoint is functional with valid header.

S.No: 23

Test Case Name: Admin Coupons - Missing roll header

Input: GET /api/v1/admin/coupons without X-Roll-Number header

Expected Output: HTTP 401 with error response body

Justification: Verifies mandatory global authentication header validation.

S.No: 24

Test Case Name: Admin Coupons - Wrong roll header data type

Input: GET /api/v1/admin/coupons with header X-Roll-Number: bad-roll

Expected Output: HTTP 400 with validation error response

Justification: Ensures non-integer header values are rejected.

S.No: 25

Test Case Name: Admin Coupons - Boundary high integer roll header

Input: GET /api/v1/admin/coupons with header X-Roll-Number: 2147483647

Expected Output: HTTP 200 with valid JSON payload

Justification: Tests boundary handling for very large but valid integer header values.

S.No: 26

Test Case Name: Admin Coupons - Invalid input path segment

Input: GET /api/v1/admin/coupons/abc with valid X-Roll-Number

Expected Output: HTTP 404 not found

Justification: Validates invalid input handling for unsupported admin coupons path.

S.No: 27

Test Case Name: Admin Tickets - Valid request returns all tickets

Input: GET /api/v1/admin/tickets with header X-Roll-Number: 2024101057

Expected Output: HTTP 200 with JSON payload (list or object containing ticket collection)

Justification: Confirms admin tickets inspection endpoint is reachable and returns data.

S.No: 28

Test Case Name: Admin Tickets - Missing roll header

Input: GET /api/v1/admin/tickets without X-Roll-Number header

Expected Output: HTTP 401 with error response body

Justification: Ensures global header validation remains consistent on tickets endpoint.

S.No: 29

Test Case Name: Admin Tickets - Wrong roll header data type

Input: GET /api/v1/admin/tickets with header X-Roll-Number: x-y-z

Expected Output: HTTP 400 with validation error response

Justification: Validates strict type checking for required roll number header.

S.No: 30

Test Case Name: Admin Addresses - Valid request returns all addresses

Input: GET /api/v1/admin/addresses with header X-Roll-Number: 2024101057

Expected Output: HTTP 200 with JSON payload (list or object containing address collection)

Justification: Verifies admin addresses endpoint returns cross-user address data.

S.No: 31

Test Case Name: Admin Addresses - Missing roll header

Input: GET /api/v1/admin/addresses without X-Roll-Number header

Expected Output: HTTP 401 with error response body

Justification: Confirms mandatory authentication enforcement for admin addresses endpoint.

S.No: 32

Test Case Name: Admin Addresses - Wrong roll header data type

Input: GET /api/v1/admin/addresses with header X-Roll-Number: not-an-int

Expected Output: HTTP 400 with validation error response

Justification: Ensures invalid header type is rejected consistently.

S.No: 33

Endpoint tested: GET /api/v1/admin/coupons

Request payload: Method: GET, URL: http://localhost:8080/api/v1/admin/coupons, headers: {"X-Roll-Number": "2024101057"}, body: None

Expected result: HTTP 200 with full coupon list including expired coupons for admin inspection.

Actual result observed: HTTP 200 returned, but expired coupons were missing from the response, making admin inspection incomplete.