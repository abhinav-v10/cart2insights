# Code Guide - how to understand and explain every part of the project

## 1. Data flow (the story in one picture)

```
data/raw/*.csv  (9 original files)
      |   notebooks 01-02: understand and check quality (nothing is changed)
      v
notebook 03: CLEAN  ->  data/cleaned/*.csv
      |
      v   scripts/load_to_database.py  (SQLAlchemy + sql/schema.sql)
MySQL database "cart2insights"  (9 tables with primary keys and foreign keys)
      |
      |-- notebook 04: SQL analysis (sql/01..07 files)
      |-- notebook 05: FEATURE ENGINEERING -> 3 new tables: order_features, customer_features, seller_features
      |-- notebook 06: EDA (data read from SQL)
      |-- notebook 07: statistical tests (data read from SQL)
      v
streamlit/app.py  -> interactive dashboard (reads SQL through queries.py)
```
Rule of thumb: **Pandas for cleaning and feature building, SQL for storage and business questions, Streamlit for presentation.**

## 2. What each file does

### Notebooks (run them in order, each top to bottom)
| Notebook | What it does |
|---|---|
| `01_data_understanding` | Loads the 9 CSVs, shows shape / columns / dtypes, identifies PKs and FKs, draws the ER diagram (`docs/er_diagram.png`). |
| `02_data_quality_analysis` | Checks missing values, duplicates, wrong types, invalid values, outliers (IQR), PK uniqueness, FK orphans. Ends with an issue -> decision table. Changes nothing. |
| `03_data_cleaning` | One function per table (`clean_orders`, `clean_products`, ...). Fixes the issues from notebook 02, validates with `assert`, saves `data/cleaned/*.csv`. |
| `04_sql_analysis` | Reads the `sql/*.sql` files and runs each query (31 queries: WHERE, GROUP BY/HAVING, joins, subqueries, CTEs, window functions, aggregations). |
| `05_feature_engineering` | Builds order, customer and seller features with Pandas and saves them as database tables. |
| `06_eda` | Univariate, bivariate, multivariate, trend, correlation and distribution analysis with labelled charts. |
| `07_statistical_analysis` | t-test, ANOVA, chi-square: hypothesis -> test -> assumptions -> p-value -> decision -> business insight. |

### Scripts and app
| File | What it does |
|---|---|
| `sql/schema.sql` | `CREATE TABLE` statements with PRIMARY KEY / FOREIGN KEY / NOT NULL. |
| `sql/01..07_*.sql` | The analysis queries. Each starts with `-- QUESTION:` (the business question). |
| `scripts/load_to_database.py` | `main()` -> `get_engine()` -> `create_tables()` (runs schema.sql) -> `load_table()` for each CSV (parents first) -> `verify_row_counts()`. |
| `streamlit/database.py` | Reads `.env` (python-dotenv), builds the SQLAlchemy engine for MySQL, falls back to a local SQLite file if MySQL cannot be reached. |
| `streamlit/queries.py` | Every SQL string used by the dashboard, with `:named` parameters for the filters. |
| `streamlit/utils.py` | `run_query` (cached with `st.cache_data`), `get_cached_engine` (`st.cache_resource`), formatting helpers and chart helpers. |
| `streamlit/app.py` | `build_sidebar()` (menu + filters) and one function per page (`show_delivery`, ...). `main()` picks the page. |

## 3. Key definitions (say these exactly in the evaluation)
- **Revenue / total order value** = `price + freight_value` of the items of **delivered** orders.
- **Average order value (AOV)** = revenue / number of delivered orders.
- **Real customer** = `customer_unique_id` (the `customer_id` changes for every order).
- **Delivery days** = delivery date - purchase date. **Delivery delay** = delivery date - *estimated* date. **Delayed** = delay > 0.
- **Repeat customer** = placed more than one order.
- **Main category of an order** = category of its most expensive item.

## 4. Important design decisions and why
- One review per order (latest) -> joins never duplicate orders.
- Geolocation reduced to one row per zip code -> a real primary key and a small table.
- Outliers kept (they are real big purchases); medians and log scales used when reporting.
- Credentials only in `.env` (git-ignored). `.env.example` shows the format.
- Dashboard filters are SQL parameters, not string concatenation -> readable and safe from SQL injection.
- A SQLite fallback exists so the project still runs if the MySQL login is wrong; it is a convenience, the target database is MySQL.

---

## 5. The 15 most likely viva questions (with short answers)

**1. What is the business problem and what did you do about it?**
An e-commerce platform has data spread over 9 related tables. I cleaned and connected them, stored them in MySQL, analysed sales, customers, sellers, delivery and reviews with SQL, Python and statistics, and built a dashboard with recommendations.

**2. Explain the ER diagram. What are the primary and foreign keys?**
`orders` is the central table (PK `order_id`, FK `customer_id` -> customers). `order_items` has a composite PK (`order_id`, `order_item_id`) and FKs to orders, products and sellers. Payments and reviews link to orders. Products link to the category translation table. Zip-code links to geolocation are logical only.

**3. Why is there both `customer_id` and `customer_unique_id`?**
`customer_id` is created per order, so one person gets many ids. `customer_unique_id` identifies the person, so it must be used to count customers and find repeat buyers.

**4. What data quality problems did you find and how did you fix them?**
Dates stored as text (converted), 166 carrier dates before purchase and 6 non-delivered orders with a delivery date (set to NULL), repeated review ids and 551 orders with 2+ reviews (kept the latest), 5 invalid payments (dropped), 610 products without category (`unknown` + median fill), 261k duplicate geolocation rows (one row per zip), messy seller cities (standardised).

**5. How did you handle missing values, and why the median?**
It depends on meaning: missing delivery dates for unfinished orders are real so they stay NULL; missing product sizes are filled with the median because those columns are skewed and the median is not pulled by extremes; unknown category gets the label `unknown` instead of deleting products.

**6. How did you detect outliers and why did you keep them?**
IQR rule: below Q1 - 1.5*IQR or above Q3 + 1.5*IQR. Price, freight and weight have 8-14% "outliers" but they are real purchases (e.g. an R$6,735 item), so I kept them and used medians and log scales.

**7. How does Python connect to MySQL without hardcoding the password?**
`python-dotenv` loads `DB_HOST`, `DB_USER`, `DB_PASSWORD`, ... from a `.env` file that is in `.gitignore`. `database.py` builds a SQLAlchemy URL (`mysql+pymysql://user:password@host:port/db`) from them.

**8. What is the difference between WHERE and HAVING? Between a CTE and a subquery?**
WHERE filters rows before grouping; HAVING filters groups after `GROUP BY` (e.g. states with more than 1,000 customers). A subquery is a query nested inside another; a CTE (`WITH ... AS`) gives the intermediate result a name at the top so the query reads step by step - same result, better readability.

**9. Show a window function and say why you used it.**
`LAG(revenue) OVER (ORDER BY purchase_month)` gives the previous month's revenue next to the current one to compute growth %, without collapsing rows like GROUP BY does. `ROW_NUMBER() ... PARTITION BY seller_state` ranks sellers inside each state.

**10. What features did you engineer?**
Order: total order value, delivery days, delivery delay, delayed flag. Customer: order count, total spending, average order value, repeat flag. Seller: revenue, order count, items sold, average review. They are saved as tables so EDA, tests and the dashboard share them.

**11. Explain the t-test: hypothesis, assumptions, result.**
H0: delayed orders do not have lower mean review score than on-time ones; H1: they do (one-sided). Independent groups, large samples (CLT), Levene shows unequal variances so I used Welch's t-test; Mann-Whitney confirmed it. Result: 2.56 vs 4.29, p < 0.001, Cohen's d = -1.21: reject H0 - delay strongly lowers satisfaction.

**12. Why ANOVA and what did you do about the assumptions?**
More than two groups (26 categories), so one-way ANOVA rather than many t-tests (which inflate false positives). Order value is right-skewed, so I log-transformed it; Levene was significant but groups are large, and Kruskal-Wallis (no assumptions) agreed. F = 386.5, p < 0.001, eta-squared = 0.098: category differs significantly but explains only ~10%.

**13. What does the chi-square result mean? Is it important in practice?**
Payment method and order status are statistically associated (p < 0.001) but Cramer's V is 0.03, i.e. negligible - with ~99k orders even tiny differences are significant. The only visible pattern is more cancellations for voucher orders (2.8% vs 0.5%). I merged rare statuses so all expected counts were at least 5.

**14. How does the dashboard work and how is it fast?**
Sidebar radio selects the page; sidebar filters (date range, category, state) become SQL parameters. All SQL lives in `queries.py`, the connection in `database.py`. `st.cache_resource` keeps one engine; `st.cache_data` caches query results so a repeated filter does not hit the database again.

**15. What are the main insights and recommendations? What would you improve?**
Late delivery is the biggest driver of bad reviews (-1.7 points); the north-east waits 18-21 days vs 7 in São Paulo; only 3% of customers repeat; sellers and categories are concentrated. Recommend better delivery promises and regional logistics, a loyalty programme, seller support and basket-building offers. Improvements: forecasting, customer segmentation (RFM), review text analysis, a delay prediction model, deployment.

---

## 6. Tips for the live evaluation
- Run `streamlit run streamlit/app.py` before you start; know which page shows which brief requirement.
- Be ready to open `queries.py` and explain one query line by line (e.g. `DELAY_VS_REVIEW`).
- Be ready to explain one cleaning function (`clean_orders`) and one test (the t-test) from start to finish.
- If asked "why SQLite?": it is only an automatic fallback when MySQL is unreachable; the target database is MySQL.
