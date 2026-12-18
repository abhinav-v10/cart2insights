-- ============================================================
-- 05  CTEs (WITH ... AS): name an intermediate result, then query it like a table.
-- A delivery counts as "on time" when delivered on or before the estimated date.
-- ============================================================

-- QUESTION: Which states (with 500+ delivered orders) have the lowest on-time delivery rate?
WITH delivered_orders AS (
    SELECT o.order_id,
           c.customer_state,
           CASE WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date
                THEN 1 ELSE 0 END AS is_on_time
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT customer_state,
       COUNT(*) AS delivered_orders,
       ROUND(100.0 * SUM(is_on_time) / COUNT(*), 1) AS on_time_percent
FROM delivered_orders
GROUP BY customer_state
HAVING COUNT(*) >= 500
ORDER BY on_time_percent
LIMIT 10;

-- QUESTION: What is the typical order value (count, average, largest)?
WITH order_values AS (
    SELECT order_id, SUM(price + freight_value) AS order_value
    FROM order_items
    GROUP BY order_id
)
SELECT COUNT(*) AS orders_with_items,
       ROUND(AVG(order_value), 2) AS average_order_value,
       ROUND(MAX(order_value), 2) AS largest_order_value
FROM order_values;

-- QUESTION: Do late deliveries get lower review scores? (two CTEs joined together)
WITH delivery_status AS (
    SELECT order_id,
           CASE WHEN order_delivered_customer_date <= order_estimated_delivery_date
                THEN 'on time' ELSE 'delayed' END AS delivery_result
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
),
review_scores AS (
    SELECT order_id, review_score FROM order_reviews
)
SELECT d.delivery_result,
       COUNT(*) AS orders,
       ROUND(AVG(r.review_score), 2) AS average_review_score
FROM delivery_status d
JOIN review_scores r ON r.order_id = d.order_id
GROUP BY d.delivery_result;

-- QUESTION: How many customers are one-time buyers versus repeat buyers?
WITH customer_orders AS (
    SELECT c.customer_unique_id, COUNT(*) AS order_count
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT CASE WHEN order_count = 1 THEN 'one-time buyer' ELSE 'repeat buyer' END AS customer_type,
       COUNT(*) AS customers
FROM customer_orders
GROUP BY CASE WHEN order_count = 1 THEN 'one-time buyer' ELSE 'repeat buyer' END;
