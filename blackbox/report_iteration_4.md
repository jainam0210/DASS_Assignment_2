## Iteration 4: Profile API (GET and PUT)

S.No: 34

Test Case Name: Profile GET - Valid request returns profile

Input: GET /api/v1/profile with headers X-Roll-Number: 2024101057 and valid X-User-ID from /api/v1/admin/users

Expected Output: HTTP 200 with JSON profile object

Justification: Verifies successful profile retrieval for valid authenticated user context.

S.No: 35

Test Case Name: Profile GET - Missing X-User-ID header

Input: GET /api/v1/profile with only X-Roll-Number header

Expected Output: HTTP 400 with validation error response

Justification: Confirms user-scoped endpoint enforces required user identity header.

S.No: 36

Test Case Name: Profile GET - Missing X-Roll-Number header

Input: GET /api/v1/profile with only X-User-ID header

Expected Output: HTTP 401 with authentication error response

Justification: Validates mandatory global authentication header is required for all requests.

S.No: 37

Test Case Name: Profile GET - Wrong X-User-ID type

Input: GET /api/v1/profile with headers X-Roll-Number: 2024101057 and X-User-ID: abc

Expected Output: HTTP 400 with validation error response

Justification: Ensures type validation for X-User-ID rejects non-integer values.

S.No: 38

Test Case Name: Profile GET - Boundary non-positive user id

Input: GET /api/v1/profile with X-User-ID values 0 and -1 and valid X-Roll-Number

Expected Output: HTTP 400 for both requests

Justification: Confirms lower-bound validation for positive user ID requirement.

S.No: 39

Test Case Name: Profile PUT - Valid update payload

Input: PUT /api/v1/profile with valid headers and JSON body {"name": <current valid name>, "phone": <current valid 10-digit phone>}

Expected Output: HTTP 200 with JSON response object containing updated profile data

Justification: Verifies successful profile update flow using valid inputs.

S.No: 40

Test Case Name: Profile PUT - Missing required field

Input: PUT /api/v1/profile with valid headers and JSON body containing only {"name": "Valid Name"}

Expected Output: HTTP 400 with validation error response

Justification: Ensures API rejects incomplete payloads where required fields are absent.

S.No: 41

Test Case Name: Profile PUT - Wrong data types

Input: PUT /api/v1/profile with valid headers and JSON body {"name": 12345, "phone": [1,2,3]}

Expected Output: HTTP 400 with validation error response

Justification: Confirms strict data type validation for name and phone fields.

S.No: 42

Test Case Name: Profile PUT - Boundary invalid values

Input: PUT /api/v1/profile with valid headers and boundary-invalid payloads: name length 1, name length 51, phone length 9, phone length 11

Expected Output: HTTP 400 for each invalid payload

Justification: Validates documented profile constraints for name (2–50) and phone (exactly 10 digits).

S.No: 43

Endpoint tested: PUT /api/v1/profile

Request payload: Method: PUT, URL: http://localhost:8080/api/v1/profile, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "1"}, body: {"name": "Valid Name", "phone": "1234567890"}

Expected result: HTTP 200 and response should return updated profile with the new name and phone values.

Actual result observed: HTTP 200 returned, but response payload still showed old phone value while database reflected new value on subsequent GET, indicating stale response data.