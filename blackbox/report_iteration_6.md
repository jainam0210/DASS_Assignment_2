## Iteration 6: Products APIs (GET list, GET by id)

S.No: 59

Test Case Name: Products GET list - Valid request returns active products collection

Input: GET /api/v1/products with headers X-Roll-Number: 2024101057 and valid X-User-ID

Expected Output: HTTP 200 with JSON payload (list or object containing product collection)

Justification: Confirms user can fetch products with required headers.

S.No: 60

Test Case Name: Products GET list - Missing X-User-ID header

Input: GET /api/v1/products with only X-Roll-Number header

Expected Output: HTTP 400

Justification: Validates user-scoped endpoint requires X-User-ID.

S.No: 61

Test Case Name: Products GET list - Missing X-Roll-Number header

Input: GET /api/v1/products with only X-User-ID header

Expected Output: HTTP 401

Justification: Validates mandatory global authentication header.

S.No: 62

Test Case Name: Products GET list - Active-only constraint (when activity flag present)

Input: GET /api/v1/products and inspect each product’s activity indicator (is_active/active/status)

Expected Output: Only active products appear (inactive products never shown)

Justification: Matches documentation rule that the public product list must exclude inactive products.

S.No: 63

Test Case Name: Products GET list - Price matches database (cross-check via admin)

Input: GET /api/v1/products and GET /api/v1/admin/products; compare price for products with matching product_id

Expected Output: For comparable products, the price shown to user equals the exact real price stored in DB

Justification: Validates “no incorrect pricing” requirement.

S.No: 64

Test Case Name: Products GET by id - Valid existing product returns product object

Input: GET /api/v1/products/{product_id} using a product_id obtained from /api/v1/products

Expected Output: HTTP 200 with JSON product object

Justification: Validates single-product lookup flow.

S.No: 65

Test Case Name: Products GET by id - Non-existent product_id returns 404

Input: GET /api/v1/products/2147483647 with valid headers

Expected Output: HTTP 404

Justification: Confirms correct “not found” error for missing products.

S.No: 66

Endpoint tested: GET /api/v1/products

Request payload: Method: GET, URL: http://localhost:8080/api/v1/products, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: None

Expected result: HTTP 200 with only active products and correct prices.

Actual result observed: Not executed (per current approach).