## Iteration 12: Orders APIs (list/detail/cancel/invoice)

S.No: 114

Test Case Name: Orders GET list - Valid request returns user orders

Input: GET /api/v1/orders with headers X-Roll-Number: 2024101057 and valid X-User-ID

Expected Output: HTTP 200 with JSON payload containing orders collection

Justification: Confirms user can view their order history.

S.No: 115

Test Case Name: Orders GET list - Missing X-User-ID header

Input: GET /api/v1/orders with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Validates user-scoped enforcement of X-User-ID.

S.No: 116

Test Case Name: Orders GET detail - Existing order_id returns order details (data-driven)

Input: GET /api/v1/orders; pick an order_id; GET /api/v1/orders/{order_id}

Expected Output: HTTP 200 with JSON order object

Justification: Validates order detail lookup.

S.No: 117

Test Case Name: Orders GET detail - Non-existent order_id returns 404

Input: GET /api/v1/orders/2147483647

Expected Output: HTTP 404

Justification: Confirms correct error for missing order.

S.No: 118

Test Case Name: Orders cancel - Non-existent order_id returns 404

Input: POST /api/v1/orders/2147483647/cancel

Expected Output: HTTP 404

Justification: Validates correct error for canceling a missing order.

S.No: 119

Test Case Name: Orders cancel - Delivered order cannot be cancelled (data-driven)

Input: From /api/v1/orders pick an order with status DELIVERED; POST cancel

Expected Output: HTTP 400

Justification: Matches rule that delivered orders cannot be cancelled.

S.No: 120

Test Case Name: Orders invoice - Existing order invoice returns totals; subtotal+gst=total (when fields present)

Input: GET /api/v1/orders; pick an order_id; GET /api/v1/orders/{order_id}/invoice

Expected Output: HTTP 200 with numeric fields subtotal, gst, total; must satisfy subtotal + gst = total

Justification: Validates invoice arithmetic consistency.

S.No: 121

Endpoint tested: GET /api/v1/orders/{order_id}/invoice

Request payload: Method: GET, URL: http://localhost:8080/api/v1/orders/{order_id}/invoice, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: None

Expected result: Invoice shows subtotal, GST (5%), and total, with exact consistency.

Actual result observed: Not executed (per current approach).