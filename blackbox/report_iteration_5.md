## Iteration 5: Addresses APIs (GET/POST/PUT/DELETE)

S.No: 44

Test Case Name: Addresses GET - Valid request returns address collection

Input: GET /api/v1/addresses with headers X-Roll-Number: 2024101057 and valid X-User-ID

Expected Output: HTTP 200 with JSON payload (list or object containing addresses collection)

Justification: Verifies user can fetch their saved addresses with required headers.

S.No: 45

Test Case Name: Addresses GET - Missing X-User-ID header

Input: GET /api/v1/addresses with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Confirms user-scoped endpoints enforce X-User-ID.

S.No: 46

Test Case Name: Addresses GET - Missing X-Roll-Number header

Input: GET /api/v1/addresses with only X-User-ID header

Expected Output: HTTP 401

Justification: Validates mandatory global authentication header requirement.

S.No: 47

Test Case Name: Addresses POST - Valid payload creates address

Input: POST /api/v1/addresses with valid headers and JSON body {label: HOME, street: valid length (5–100), city: valid length (2–50), pincode: 6 digits, is_default: false}

Expected Output: HTTP 200/201 with response containing a message and the created address object including assigned address_id

Justification: Verifies successful address creation and server-assigned ID behavior.

S.No: 48

Test Case Name: Addresses POST - Invalid label rejected

Input: POST /api/v1/addresses with label not in {HOME, OFFICE, OTHER}

Expected Output: HTTP 400

Justification: Validates label enum constraint.

S.No: 49

Test Case Name: Addresses POST - Street too short / too long rejected

Input: POST /api/v1/addresses with street length 4 and 101

Expected Output: HTTP 400 for both

Justification: Validates street length constraints (5–100).

S.No: 50

Test Case Name: Addresses POST - City too short / too long rejected

Input: POST /api/v1/addresses with city length 1 and 51

Expected Output: HTTP 400 for both

Justification: Validates city length constraints (2–50).

S.No: 51

Test Case Name: Addresses POST - Pincode invalid (length and non-digit)

Input: POST /api/v1/addresses with pincode length 5, length 7, and non-numeric

Expected Output: HTTP 400

Justification: Validates pincode constraint (exactly 6 digits).

S.No: 52

Test Case Name: Addresses POST - Missing X-User-ID header

Input: POST /api/v1/addresses with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Confirms user-scoped POST requires user identity.

S.No: 53

Test Case Name: Addresses PUT - Update street returns updated data

Input: PUT /api/v1/addresses/{address_id} with valid headers and JSON body {street: new valid street, is_default: false}

Expected Output: HTTP 200 and response must show the updated street (not stale/old data)

Justification: Validates update behavior + “response reflects new data” requirement.

S.No: 54

Test Case Name: Addresses PUT - Attempt to change immutable fields rejected

Input: PUT /api/v1/addresses/{address_id} attempting to change label/city/pincode

Expected Output: HTTP 400

Justification: Confirms only street and is_default are mutable via update endpoint.

S.No: 55

Test Case Name: Addresses PUT - Non-existent address_id returns 404

Input: PUT /api/v1/addresses/2147483647 with valid headers

Expected Output: HTTP 404

Justification: Validates correct error handling for missing resources.

S.No: 56

Test Case Name: Addresses DELETE - Non-existent address_id returns 404

Input: DELETE /api/v1/addresses/2147483647 with valid headers

Expected Output: HTTP 404

Justification: Confirms delete for missing resource returns not found.

S.No: 57

Test Case Name: Addresses DELETE - Deleting existing address succeeds

Input: DELETE /api/v1/addresses/{address_id} created via POST

Expected Output: HTTP 200/204

Justification: Verifies address cleanup path works for existing resource.

S.No: 58

Endpoint tested: PUT /api/v1/addresses/{address_id}

Request payload: Method: PUT, URL: http://localhost:8080/api/v1/addresses/{address_id}, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"street": "Updated Street ...", "is_default": false}

Expected result: HTTP 200 and response payload contains the new updated street value.

Actual result observed: Not executed (per current approach).