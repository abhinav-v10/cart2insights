-- ============================================================
-- 06  WINDOW FUNCTIONS
-- They calculate across related rows WITHOUT collapsing them (unlike GROUP BY).
-- ============================================================

-- QUESTION: How fast does monthly revenue grow compared with the previous month, from 2017 on? (LAG)
-- (2016 is skipped: the shop had only a handful of orders, so growth percentages would be meaningless)
WITH monthly_revenue AS (
    SELECT o.purchase_month, SUM(oi.price + oi.freight_value) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.purchase_month >= '2017-01'
    GROUP BY o.purchase_month
)
SELECT purchase_month,
       ROUND(revenue, 2) AS revenue,
       ROUND(LAG(revenue) OVER (ORDER BY purchase_month), 2) AS previous_month_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY purchase_month))
             / LAG(revenue) OVER (ORDER BY purchase_month), 1) AS growth_percent
FROM monthly_revenue
ORDER BY purchase_month;

-- QUESTION: What is the cumulative (running total) revenue over time? (SUM OVER)
WITH monthly_revenue AS (
    SELECT o.purchase_month, SUM(oi.price + oi.freight_value) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.purchase_month
)
SELECT purchase_month,
       ROUND(revenue, 2) AS revenue,
       ROUND(SUM(revenue) OVER (ORDER BY purchase_month), 2) AS running_total
FROM monthly_revenue
ORDER BY purchase_month;

-- QUESTION: How do categories rank by revenue and what share of total revenue does each hold? (RANK)
WITH category_revenue AS (
    SELECT p.category_english, SUM(oi.price + oi.freight_value) AS revenue
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY p.category_english
)
SELECT RANK() OVER (ORDER BY revenue DESC) AS revenue_rank,
       category_english,
       ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS percent_of_total
FROM category_revenue
ORDER BY revenue_rank
LIMIT 10;

-- QUESTION: Who are the top 2 sellers inside each of the biggest states? (ROW_NUMBER with PARTITION BY)
WITH seller_revenue AS (
    SELECT s.seller_state, s.seller_id, SUM(oi.price) AS item_revenue
    FROM order_items oi
    JOIN sellers s ON s.seller_id = oi.seller_id
    GROUP BY s.seller_state, s.seller_id
),
ranked_sellers AS (
    SELECT seller_state, seller_id, item_revenue,
           ROW_NUMBER() OVER (PARTITION BY seller_state ORDER BY item_revenue DESC) AS rank_in_state
    FROM seller_revenue
)
SELECT seller_state, rank_in_state, seller_id, ROUND(item_revenue, 2) AS item_revenue
FROM ranked_sellers
WHERE rank_in_state <= 2
ORDER BY item_revenue DESC
LIMIT 10;
