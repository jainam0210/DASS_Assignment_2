## Iteration 13: Reviews APIs (GET/POST)

S.No: 122

Test Case Name: Reviews GET - Valid request returns reviews payload

Input: GET /api/v1/products/{product_id}/reviews with headers X-Roll-Number: 2024101057 and valid X-User-ID

Expected Output: HTTP 200 with reviews JSON payload

Justification: Confirms reviews can be fetched for a product.

S.No: 123

Test Case Name: Reviews POST - Rating outside 1..5 rejected

Input: POST /api/v1/products/{product_id}/reviews with rating 0 and 6

Expected Output: HTTP 400

Justification: Validates rating constraint (1–5).

S.No: 124

Test Case Name: Reviews POST - Comment length constraints enforced

Input: POST review with comment length 0 and 201

Expected Output: HTTP 400

Justification: Validates comment constraint (1–200 characters).

S.No: 125

Test Case Name: Reviews POST - Valid review creation then average rating field sanity (when exposed)

Input: POST valid review {rating: 5, comment: "..."}; then GET reviews and check average rating field is numeric and non-negative

Expected Output: POST HTTP 200; GET HTTP 200; average rating is a proper decimal calculation when field exists

Justification: Validates successful review creation and correctness of average rating reporting.

S.No: 126

Endpoint tested: POST /api/v1/products/{product_id}/reviews

Request payload: Method: POST, URL: http://localhost:8080/api/v1/products/{product_id}/reviews, headers: {"X-Roll-Number": "2024101057", "X-User-ID": "<valid>"}, body: {"rating": 5, "comment": "Test review ..."}

Expected result: Accepts ratings 1..5 and comments 1..200; updates review list/average accordingly.

Actual result observed: Not executed (per current approach).