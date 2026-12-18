-- ============================================================
-- 02  GROUP BY and HAVING
-- GROUP BY puts rows into groups; HAVING filters the groups (WHERE filters single rows).
-- ============================================================

-- QUESTION: How many orders are in each order status?
SELECT order_status, COUNT(*) AS total_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- QUESTION: How is money split across payment types (number of payments, total value, average value)?
SELECT payment_type,
       COUNT(*) AS payments,
       ROUND(SUM(payment_value), 2) AS total_value,
       ROUND(AVG(payment_value), 2) AS average_value
FROM order_payments
GROUP BY payment_type
ORDER BY total_value DESC;

-- QUESTION: Which states have more than 1,000 real customers? (customer_unique_id = one person)
SELECT customer_state, COUNT(DISTINCT customer_unique_id) AS customers
FROM customers
GROUP BY customer_state
HAVING COUNT(DISTINCT customer_unique_id) > 1000
ORDER BY customers DESC;

-- QUESTION: Which sellers sold more than 100 items?
SELECT seller_id, COUNT(*) AS items_sold, ROUND(SUM(price), 2) AS item_revenue
FROM order_items
GROUP BY seller_id
HAVING COUNT(*) > 100
ORDER BY items_sold DESC
LIMIT 10;
