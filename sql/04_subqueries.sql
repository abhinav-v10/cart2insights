-- ============================================================
-- 04  SUBQUERIES (a query inside another query)
-- ============================================================

-- QUESTION: How many items cost more than the average item price? (subquery returns one number)
SELECT COUNT(*) AS items_above_average_price,
       (SELECT ROUND(AVG(price), 2) FROM order_items) AS average_price
FROM order_items
WHERE price > (SELECT AVG(price) FROM order_items);

-- QUESTION: What share of reviews is each score from 1 to 5? (subquery gives the total)
SELECT review_score,
       COUNT(*) AS reviews,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM order_reviews), 1) AS percent_of_reviews
FROM order_reviews
GROUP BY review_score
ORDER BY review_score;

-- QUESTION: How many real customers ordered more than once? (subquery in FROM)
SELECT COUNT(*) AS repeat_customers
FROM (
    SELECT c.customer_unique_id
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
    HAVING COUNT(*) > 1
) AS repeat_buyers;

-- QUESTION: How many products were never sold? (NOT IN with a subquery)
SELECT COUNT(*) AS products_never_sold
FROM products
WHERE product_id NOT IN (SELECT product_id FROM order_items);

-- QUESTION: Which sellers earn more than the average seller? (subquery inside HAVING)
SELECT seller_id, ROUND(SUM(price), 2) AS item_revenue
FROM order_items
GROUP BY seller_id
HAVING SUM(price) > (
    SELECT AVG(seller_total)
    FROM (SELECT SUM(price) AS seller_total FROM order_items GROUP BY seller_id) AS seller_totals
)
ORDER BY item_revenue DESC
LIMIT 10;
