## Iteration 7: Cart APIs (GET/add/update/remove/clear)

S.No: 67

Test Case Name: Cart GET - Valid request returns cart state

Input: GET /api/v1/cart with headers X-Roll-Number: 2024101057 and valid X-User-ID

Expected Output: HTTP 200 with cart JSON payload

Justification: Confirms cart can be retrieved for a user.

S.No: 68

Test Case Name: Cart GET - Missing X-User-ID header

Input: GET /api/v1/cart with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Validates user-scoped enforcement of X-User-ID.

S.No: 69

Test Case Name: Cart GET - Missing X-Roll-Number header

Input: GET /api/v1/cart with only X-User-ID header

Expected Output: HTTP 401

Justification: Validates mandatory global authentication header.

S.No: 70

Test Case Name: Cart GET - Wrong X-Roll-Number type

Input: GET /api/v1/cart with X-Roll-Number: abc and valid X-User-ID

Expected Output: HTTP 400

Justification: Ensures non-integer roll number is rejected.

S.No: 71

Test Case Name: Cart POST add - Quantity 0 or negative rejected

Input: POST /api/v1/cart/add with quantity 0 and -1

Expected Output: HTTP 400

Justification: Enforces minimum quantity rule (must be at least 1).

S.No: 72

Test Case Name: Cart POST add - Non-existent product rejected

Input: POST /api/v1/cart/add with product_id 2147483647 and quantity 1

Expected Output: HTTP 404

Justification: Validates missing product handling.

S.No: 73

Test Case Name: Cart POST add - Quantity greater than stock rejected (when stock visible)

Input: Choose an in-stock product via admin products; POST /api/v1/cart/add with quantity stock+1

Expected Output: HTTP 400

Justification: Validates “cannot add more than stock” rule.

S.No: 74

Test Case Name: Cart POST add - Adding same product twice accumulates quantity

Input: Clear cart, add product_id with quantity 1, then add same product_id with quantity 1 again

Expected Output: HTTP 200/201 on both adds; subsequent GET shows quantity increased (not replaced)

Justification: Validates documented accumulation behavior.

S.No: 75

Test Case Name: Cart POST add - Missing X-User-ID header

Input: POST /api/v1/cart/add with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Ensures user-scoped write operation requires X-User-ID.

S.No: 76

Test Case Name: Cart POST add - Missing X-Roll-Number header

Input: POST /api/v1/cart/add with only X-User-ID header

Expected Output: HTTP 401

Justification: Ensures global authentication header is mandatory for cart operations.

S.No: 77

Test Case Name: Cart POST add - Wrong body types rejected

Input: POST /api/v1/cart/add with body {product_id: "not-an-int", quantity: "1"}

Expected Output: HTTP 400

Justification: Validates strict request body type checking.

S.No: 78

Test Case Name: Cart POST update - Valid update changes cart quantity

Input: POST /api/v1/cart/update after adding an item; set quantity from 1 to 2

Expected Output: HTTP 200/201 and subsequent GET reflects updated quantity

Justification: Validates update flow and persistence.

S.No: 79

Test Case Name: Cart POST update - Quantity 0 rejected

Input: POST /api/v1/cart/update with quantity 0

Expected Output: HTTP 400

Justification: Enforces update quantity minimum (at least 1).

S.No: 80

Test Case Name: Cart POST remove - Removing product not in cart returns 404

Input: Clear cart, then POST /api/v1/cart/remove with a product_id not present in cart

Expected Output: HTTP 404

Justification: Validates correct “not in cart” error.

S.No: 81

Test Case Name: Cart POST remove - Removing existing product succeeds

Input: Add an item, remove it, then remove again

Expected Output: First remove HTTP 200/204, second remove HTTP 404

Justification: Validates remove happy-path and error on second remove.

S.No: 82

Test Case Name: Cart DELETE clear - Clears cart successfully

Input: DELETE /api/v1/cart/clear with valid headers

Expected Output: HTTP 200/204

Justification: Confirms cart can be cleared in one operation.

S.No: 83

Test Case Name: Cart GET - Subtotal and total consistency (when fields present)

Input: Add one item to cart; verify each item subtotal = quantity * unit_price; verify cart total equals sum of subtotals

Expected Output: Correct arithmetic with no missing/uncounted items

Justification: Validates pricing correctness rules for cart computations.

S.No: 84

Endpoint tested: POST /api/v1/cart/add

Request payload: Method: POST, URL: http://localhost:8080/api/v1/cart/add, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"product_id": "<valid>", "quantity": 1}

Expected result: HTTP 200/201 and cart shows the added item.

Actual result observed: Not executed (per current approach).