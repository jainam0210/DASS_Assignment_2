## Iteration 14: Support Tickets APIs (create/list/update)

S.No: 127

Test Case Name: Support ticket create - Missing X-User-ID header

Input: POST /api/v1/support/ticket with only X-Roll-Number header and body {subject, message}

Expected Output: HTTP 400

Justification: Validates user-scoped enforcement of X-User-ID.

S.No: 128

Test Case Name: Support ticket create - Subject length constraints enforced

Input: POST create with subject length 4 and 101

Expected Output: HTTP 400

Justification: Validates subject constraint (5–100).

S.No: 129

Test Case Name: Support ticket create - Message length constraints enforced

Input: POST create with message length 0 and 501

Expected Output: HTTP 400

Justification: Validates message constraint (1–500).

S.No: 130

Test Case Name: Support ticket create - Valid ticket starts OPEN and message preserved (when fields exposed)

Input: POST create with valid subject/message

Expected Output: HTTP 200; status is OPEN; message returned matches exactly submitted message (if response echoes fields)

Justification: Validates initial status and exact message storage requirement.

S.No: 131

Test Case Name: Support ticket list - Valid request returns user ticket collection

Input: GET /api/v1/support/tickets with valid headers

Expected Output: HTTP 200 with JSON payload containing tickets list

Justification: Confirms user can view their tickets.

S.No: 132

Test Case Name: Support ticket update - Only forward status transitions allowed

Input: Create ticket; PUT /api/v1/support/tickets/{ticket_id} status OPEN->IN_PROGRESS->CLOSED; then attempt CLOSED->OPEN

Expected Output: Forward transitions HTTP 200; reverse transition HTTP 400

Justification: Validates monotonic status transition rule.

S.No: 133

Endpoint tested: PUT /api/v1/support/tickets/{ticket_id}

Request payload: Method: PUT, URL: http://localhost:8080/api/v1/support/tickets/{ticket_id}, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"status": "IN_PROGRESS"}

Expected result: Status can only move forward (OPEN->IN_PROGRESS->CLOSED).

Actual result observed: Not executed (per current approach).