-- ============================================================
-- 01  SELECT, WHERE, ORDER BY
-- Each block starts with "-- QUESTION:" (the business question) followed by one query.
-- ============================================================

-- QUESTION: What were the first 10 delivered orders placed in November 2017 (Black Friday month)?
SELECT order_id, order_status, order_purchase_timestamp
FROM orders
WHERE purchase_month = '2017-11'
  AND order_status = 'delivered'
ORDER BY order_purchase_timestamp
LIMIT 10;

-- QUESTION: Which 10 individual items had the highest price?
SELECT order_id, product_id, price, freight_value
FROM order_items
ORDER BY price DESC
LIMIT 10;

-- QUESTION: Which large payments (over 1000) were split into 10 or more installments?
SELECT order_id, payment_type, payment_installments, payment_value
FROM order_payments
WHERE payment_installments >= 10
  AND payment_value > 1000
ORDER BY payment_value DESC
LIMIT 10;

-- QUESTION: What are the most recent 1-star reviews that include a written comment?
SELECT order_id, review_score, review_comment_message, review_answer_timestamp
FROM order_reviews
WHERE review_score = 1
  AND review_comment_message IS NOT NULL
ORDER BY review_answer_timestamp DESC
LIMIT 10;
