-- ============================================================
-- 03  JOINS
-- Joins combine tables through their keys. Revenue = price + freight of items in DELIVERED orders.
-- ============================================================

-- QUESTION: How do revenue and number of orders change month by month?
SELECT o.purchase_month,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY o.purchase_month
ORDER BY o.purchase_month;

-- QUESTION: Which 10 product categories earn the most revenue?
SELECT p.category_english,
       COUNT(*) AS items_sold,
       ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.category_english
ORDER BY revenue DESC
LIMIT 10;

-- QUESTION: Which 10 customer states bring the most revenue?
SELECT c.customer_state,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY revenue DESC
LIMIT 10;

-- QUESTION: Which categories (with at least 200 reviewed items) have the lowest average review score?
SELECT p.category_english,
       COUNT(*) AS reviewed_items,
       ROUND(AVG(r.review_score), 2) AS average_score
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN order_reviews r ON r.order_id = oi.order_id
GROUP BY p.category_english
HAVING COUNT(*) >= 200
ORDER BY average_score
LIMIT 10;

-- QUESTION: Orders that have NO items - what status do they have? (LEFT JOIN keeps unmatched orders)
SELECT o.order_status, COUNT(*) AS orders_without_items
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.order_id
WHERE oi.order_id IS NULL
GROUP BY o.order_status
ORDER BY orders_without_items DESC;

-- QUESTION: Who are the 10 top sellers by revenue, and where are they located?
SELECT s.seller_id, s.seller_city, s.seller_state,
       COUNT(*) AS items_sold,
       ROUND(SUM(oi.price), 2) AS item_revenue
FROM order_items oi
JOIN sellers s ON s.seller_id = oi.seller_id
GROUP BY s.seller_id, s.seller_city, s.seller_state
ORDER BY item_revenue DESC
LIMIT 10;
