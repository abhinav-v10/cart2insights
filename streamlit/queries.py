"""All SQL used by the dashboard, in one place.

Rules that keep the SQL simple:
* Values typed by the user (dates, category, state) are NEVER pasted into the SQL text.
  They are passed as named parameters (:start_date, :end_date, :category, :state).
* ":category = 'All' OR ..." means "if the user chose All, ignore this filter".
* Money numbers use order_features.total_order_value (price + freight) of DELIVERED orders.

Two filter snippets are reused:
* ORDER_FILTER - for queries on the order_features table (alias f); the category filter uses the order's main category.
* ITEM_FILTER  - for queries on order items (alias oi); the category filter uses the item's own category (alias p).
"""

ORDER_FILTER = """
    f.order_status = 'delivered'
    AND f.purchase_date >= :start_date AND f.purchase_date <= :end_date
    AND (:category = 'All' OR f.main_category = :category)
    AND (:state = 'All' OR f.customer_state = :state)
"""

ITEM_FILTER = """
    f.order_status = 'delivered'
    AND f.purchase_date >= :start_date AND f.purchase_date <= :end_date
    AND (:category = 'All' OR p.category_english = :category)
    AND (:state = 'All' OR f.customer_state = :state)
"""

# Items joined with their order features and product (used by every item-level query)
ITEM_JOINS = """
    FROM order_items oi
    JOIN order_features f ON f.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
"""

# ---------- Filter options (no parameters) ----------
DATE_RANGE = "SELECT MIN(purchase_date) AS first_date, MAX(purchase_date) AS last_date FROM order_features"
CATEGORIES = "SELECT DISTINCT category_english FROM products ORDER BY category_english"
STATES = "SELECT DISTINCT customer_state FROM customers ORDER BY customer_state"

# ---------- Business overview ----------
KPI_ORDERS = f"""
    SELECT COALESCE(SUM(f.total_order_value), 0) AS revenue,
           COUNT(*) AS orders,
           COUNT(DISTINCT f.customer_unique_id) AS customers,
           AVG(f.review_score) AS average_review
    FROM order_features f
    WHERE {ORDER_FILTER}
"""

KPI_SELLERS = f"""
    SELECT COUNT(DISTINCT oi.seller_id) AS sellers
    {ITEM_JOINS}
    WHERE {ITEM_FILTER}
"""

# ---------- Sales ----------
MONTHLY_SALES = f"""
    SELECT f.purchase_month,
           COUNT(*) AS orders,
           SUM(f.total_order_value) AS revenue
    FROM order_features f
    WHERE {ORDER_FILTER}
    GROUP BY f.purchase_month
    ORDER BY f.purchase_month
"""

REVENUE_BY_CATEGORY = f"""
    SELECT p.category_english AS category,
           COUNT(*) AS items_sold,
           SUM(oi.price + oi.freight_value) AS revenue
    {ITEM_JOINS}
    WHERE {ITEM_FILTER}
    GROUP BY p.category_english
    ORDER BY revenue DESC
"""

TOP_PRODUCTS = f"""
    SELECT oi.product_id,
           p.category_english AS category,
           COUNT(*) AS units_sold,
           SUM(oi.price) AS revenue
    {ITEM_JOINS}
    WHERE {ITEM_FILTER}
    GROUP BY oi.product_id, p.category_english
    ORDER BY units_sold DESC, revenue DESC
    LIMIT 10
"""

SALES_BY_STATE = f"""
    SELECT f.customer_state AS state,
           COUNT(*) AS orders,
           SUM(f.total_order_value) AS revenue
    FROM order_features f
    WHERE {ORDER_FILTER}
    GROUP BY f.customer_state
    ORDER BY revenue DESC
"""

# ---------- Customers ----------
CUSTOMER_SUMMARY = f"""
    SELECT f.customer_unique_id,
           MIN(f.customer_state) AS state,
           COUNT(*) AS orders,
           SUM(f.total_order_value) AS spending
    FROM order_features f
    WHERE {ORDER_FILTER}
    GROUP BY f.customer_unique_id
"""

CUSTOMERS_BY_STATE = f"""
    SELECT f.customer_state AS state,
           COUNT(DISTINCT f.customer_unique_id) AS customers
    FROM order_features f
    WHERE {ORDER_FILTER}
    GROUP BY f.customer_state
    ORDER BY customers DESC
"""

# ---------- Sellers and products ----------
SELLER_SUMMARY = f"""
    SELECT oi.seller_id,
           s.seller_city,
           s.seller_state,
           COUNT(DISTINCT oi.order_id) AS orders,
           SUM(oi.price) AS revenue,
           AVG(f.review_score) AS average_review
    {ITEM_JOINS}
    JOIN sellers s ON s.seller_id = oi.seller_id
    WHERE {ITEM_FILTER}
    GROUP BY oi.seller_id, s.seller_city, s.seller_state
"""

CATEGORY_PERFORMANCE = f"""
    SELECT p.category_english AS category,
           COUNT(*) AS items_sold,
           SUM(oi.price) AS revenue,
           AVG(oi.price) AS average_price,
           AVG(f.review_score) AS average_review
    {ITEM_JOINS}
    WHERE {ITEM_FILTER}
    GROUP BY p.category_english
    HAVING COUNT(*) >= 50
    ORDER BY revenue DESC
"""

# ---------- Delivery ----------
DELIVERY_KPI = f"""
    SELECT COUNT(*) AS orders,
           AVG(f.delivery_days) AS average_delivery_days,
           100.0 * SUM(CASE WHEN f.is_delayed = 0 THEN 1 ELSE 0 END) / COUNT(*) AS on_time_percent
    FROM order_features f
    WHERE {ORDER_FILTER} AND f.delivery_days IS NOT NULL
"""

DELIVERY_RESULT = f"""
    SELECT CASE WHEN f.is_delayed = 1 THEN 'Delayed' ELSE 'On time' END AS delivery_result,
           COUNT(*) AS orders,
           AVG(f.review_score) AS average_review
    FROM order_features f
    WHERE {ORDER_FILTER} AND f.delivery_days IS NOT NULL
    GROUP BY CASE WHEN f.is_delayed = 1 THEN 'Delayed' ELSE 'On time' END
"""

DELIVERY_BY_STATE = f"""
    SELECT f.customer_state AS state,
           COUNT(*) AS orders,
           AVG(f.delivery_days) AS average_delivery_days,
           100.0 * SUM(CASE WHEN f.is_delayed = 0 THEN 1 ELSE 0 END) / COUNT(*) AS on_time_percent
    FROM order_features f
    WHERE {ORDER_FILTER} AND f.delivery_days IS NOT NULL
    GROUP BY f.customer_state
    HAVING COUNT(*) >= 30
    ORDER BY average_delivery_days
"""

# Delay buckets: the number in front keeps them in the right order when sorted
DELAY_VS_REVIEW = f"""
    SELECT CASE WHEN f.delivery_delay_days <= -7 THEN '1. Early by 7+ days'
                WHEN f.delivery_delay_days <= 0 THEN '2. On time (up to 7 days early)'
                WHEN f.delivery_delay_days <= 3 THEN '3. Late 1-3 days'
                WHEN f.delivery_delay_days <= 7 THEN '4. Late 3-7 days'
                ELSE '5. Late 7+ days' END AS delay_group,
           COUNT(*) AS orders,
           AVG(f.review_score) AS average_review
    FROM order_features f
    WHERE {ORDER_FILTER} AND f.delivery_delay_days IS NOT NULL AND f.review_score IS NOT NULL
    GROUP BY CASE WHEN f.delivery_delay_days <= -7 THEN '1. Early by 7+ days'
                  WHEN f.delivery_delay_days <= 0 THEN '2. On time (up to 7 days early)'
                  WHEN f.delivery_delay_days <= 3 THEN '3. Late 1-3 days'
                  WHEN f.delivery_delay_days <= 7 THEN '4. Late 3-7 days'
                  ELSE '5. Late 7+ days' END
    ORDER BY delay_group
"""

# ---------- Customer experience ----------
REVIEW_DISTRIBUTION = f"""
    SELECT f.review_score, COUNT(*) AS orders
    FROM order_features f
    WHERE {ORDER_FILTER} AND f.review_score IS NOT NULL
    GROUP BY f.review_score
    ORDER BY f.review_score
"""

REVIEW_BY_CATEGORY = f"""
    SELECT f.main_category AS category,
           COUNT(*) AS reviews,
           AVG(f.review_score) AS average_review
    FROM order_features f
    WHERE {ORDER_FILTER} AND f.review_score IS NOT NULL AND f.main_category IS NOT NULL
    GROUP BY f.main_category
    HAVING COUNT(*) >= 100
    ORDER BY average_review
"""

REVIEW_BY_DELIVERY_TIME = f"""
    SELECT CASE WHEN f.delivery_days <= 7 THEN '1. 0-7 days'
                WHEN f.delivery_days <= 14 THEN '2. 8-14 days'
                WHEN f.delivery_days <= 21 THEN '3. 15-21 days'
                WHEN f.delivery_days <= 30 THEN '4. 22-30 days'
                ELSE '5. Over 30 days' END AS delivery_time,
           COUNT(*) AS orders,
           AVG(f.review_score) AS average_review
    FROM order_features f
    WHERE {ORDER_FILTER} AND f.delivery_days IS NOT NULL AND f.review_score IS NOT NULL
    GROUP BY CASE WHEN f.delivery_days <= 7 THEN '1. 0-7 days'
                  WHEN f.delivery_days <= 14 THEN '2. 8-14 days'
                  WHEN f.delivery_days <= 21 THEN '3. 15-21 days'
                  WHEN f.delivery_days <= 30 THEN '4. 22-30 days'
                  ELSE '5. Over 30 days' END
    ORDER BY delivery_time
"""
