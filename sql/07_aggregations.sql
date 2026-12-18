-- ============================================================
-- 07  AGGREGATIONS (COUNT, SUM, AVG, MIN, MAX) - the headline KPIs of the business
-- ============================================================

-- QUESTION: What are the headline numbers (delivered orders only)?
SELECT COUNT(DISTINCT o.order_id) AS delivered_orders,
       ROUND(SUM(oi.price), 2) AS product_revenue,
       ROUND(SUM(oi.freight_value), 2) AS freight_revenue,
       ROUND(SUM(oi.price + oi.freight_value), 2) AS total_revenue,
       ROUND(SUM(oi.price + oi.freight_value) / COUNT(DISTINCT o.order_id), 2) AS average_order_value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered';

-- QUESTION: How many distinct customers, sellers and products are there?
SELECT (SELECT COUNT(DISTINCT customer_unique_id) FROM customers) AS customers,
       (SELECT COUNT(*) FROM sellers) AS sellers,
       (SELECT COUNT(*) FROM products) AS products,
       (SELECT ROUND(AVG(review_score), 2) FROM order_reviews) AS average_review_score;

-- QUESTION: What share of all money was paid with each payment type, and how many installments do people use?
SELECT payment_type,
       ROUND(100.0 * SUM(payment_value) / (SELECT SUM(payment_value) FROM order_payments), 1) AS percent_of_money,
       ROUND(AVG(payment_installments), 1) AS average_installments,
       MAX(payment_installments) AS most_installments
FROM order_payments
GROUP BY payment_type
ORDER BY percent_of_money DESC;

-- QUESTION: What is the date range of the data?
SELECT MIN(order_purchase_timestamp) AS first_order,
       MAX(order_purchase_timestamp) AS last_order
FROM orders;
