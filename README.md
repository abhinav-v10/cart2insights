# Cart2Insights: Decoding E-Commerce Performance

An end-to-end data analytics project (GUVI / HCL capstone) that turns 9 raw e-commerce tables into business insights
using Python, Pandas, MySQL, statistics and an interactive Streamlit dashboard.

## Objective
Analyse orders, customers, products, sellers, payments, deliveries and reviews to understand sales performance,
customer behaviour, delivery performance and customer satisfaction - and recommend actions.

## Business problem
Order, product, seller, payment, delivery and review data sit in separate related tables, so it is hard to see the
overall business picture. The goal is to clean and connect this data, store it in SQL, analyse it, test hypotheses
statistically and present the results in a dashboard.

## Project progress

- [x] Stage 1: Data understanding, data dictionary and ER diagram
- [x] Stage 2: Data quality analysis
- [x] Stage 3: Data cleaning
- [x] Stage 4: MySQL database (SQLAlchemy) - schema and data loading
- [x] Stage 5: SQL analysis
- [x] Stage 6: Feature engineering
- [x] Stage 7: Exploratory data analysis (EDA)
- [x] Stage 8: Statistical analysis (t-test, ANOVA, chi-square)
- [x] Stage 9: Streamlit dashboard
- [x] Stage 10: Business insights, code guide and final README

## Dataset
Olist Brazilian e-commerce dataset - 9 related CSV tables (about 100k orders, Sep 2016 - Oct 2018).

| Table | Rows | What it holds |
|---|---|---|
| customers | 99,441 | customer ids, city, state |
| orders | 99,441 | status and purchase / delivery dates |
| order_items | 112,650 | products and sellers per order, price, freight |
| order_payments | 103,886 | payment type, installments, value |
| order_reviews | 99,224 | review score and comments |
| products | 32,951 | category and package size |
| sellers | 3,095 | seller city and state |
| geolocation | 1,000,163 | zip code coordinates |
| category_translation | 71 | Portuguese -> English category names |

The raw CSVs are **not** included in this repository (large files). Put them in `data/raw/` to reproduce the results.
Full column descriptions: [docs/data_dictionary.md](docs/data_dictionary.md).

## Tech stack
Python 3.12, Pandas, NumPy, SciPy (statistics), Matplotlib / Seaborn / Plotly (charts), MySQL 9 with SQLAlchemy + PyMySQL,
python-dotenv (credentials), Streamlit (dashboard), Jupyter notebooks, Git / GitHub.

## Folder structure

```
cart2insights/
├── .env.example
├── .gitignore
├── .streamlit
│   └── config.toml
├── README.md
├── data
│   ├── cart2insights_local.db
│   ├── cleaned
│   │       (CSV files - not pushed to GitHub)
│   └── raw
│           (CSV files - not pushed to GitHub)
├── docs
│   ├── CODE_GUIDE.md
│   ├── Cart2Insights _ Decoding E-Commerce Performance (1).pdf
│   ├── data_dictionary.md
│   ├── er_diagram.png
│   ├── images
│   │   ├── eda_delay_vs_review.png
│   │   ├── eda_delivery_by_state.png
│   │   ├── eda_monthly_trend.png
│   │   ├── eda_price_by_category.png
│   │   ├── eda_review_scores.png
│   │   ├── stats_anova_categories.png
│   │   └── stats_chi_square.png
│   ├── insights.md
│   └── screenshots
│       ├── 01_business_overview.png
│       ├── 02_sales.png
│       ├── 03_customers.png
│       ├── 04_sellers_and_products.png
│       ├── 05_delivery.png
│       └── 06_customer_experience.png
├── notebooks
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_quality_analysis.ipynb
│   ├── 03_data_cleaning.ipynb
│   ├── 04_sql_analysis.ipynb
│   ├── 05_feature_engineering.ipynb
│   ├── 06_eda.ipynb
│   └── 07_statistical_analysis.ipynb
├── reports
├── requirements.txt
├── scripts
│   └── load_to_database.py
├── sql
│   ├── 01_select_where_orderby.sql
│   ├── 02_group_by_having.sql
│   ├── 03_joins.sql
│   ├── 04_subqueries.sql
│   ├── 05_ctes.sql
│   ├── 06_window_functions.sql
│   ├── 07_aggregations.sql
│   └── schema.sql
└── streamlit
    ├── app.py
    ├── database.py
    ├── queries.py
    ├── styles.py
    └── utils.py
```

## Methodology
1. **Understand** the 9 tables, their keys and relationships (ER diagram, data dictionary).
2. **Audit** data quality: missing values, duplicates, types, invalid values, outliers, key uniqueness.
3. **Clean** with Pandas: one function per table, every decision explained, validated with `assert` checks.
4. **Store** in MySQL through SQLAlchemy with primary and foreign keys; verify row counts.
5. **Analyse with SQL**: 31 queries covering WHERE, GROUP BY/HAVING, joins, subqueries, CTEs, window functions, aggregations.
6. **Engineer features** (order, customer, seller) and save them back to the database.
7. **Explore** with EDA (univariate, bivariate, multivariate, trend, correlation, distribution) using data pulled from SQL.
8. **Test** hypotheses statistically (hypothesis -> test -> assumptions -> p-value -> decision -> insight).
9. **Present** everything in a Streamlit dashboard and turn the findings into recommendations.

# Work done, stage by stage

## Stage 1 - Data understanding, data dictionary and ER diagram
**What:** loaded all 9 raw tables with Pandas and studied their structure (`notebooks/01_data_understanding.ipynb`).

**How:**
- Loaded each CSV into a dictionary of DataFrames with one small `load_table()` function.
- Printed shape, column names, data types and sample rows for every table.
- Identified primary keys and foreign keys, wrote [docs/data_dictionary.md](docs/data_dictionary.md) and drew the
  ER diagram with Matplotlib ([docs/er_diagram.png](docs/er_diagram.png)).

**Key results:**
- 9 tables; `orders` is the hub linking customers, items, payments and reviews.
- `customer_id` is per order; `customer_unique_id` identifies the real person (needed for repeat-customer analysis).
- Composite keys: order_items (order_id, order_item_id), order_payments (order_id, payment_sequential).
- All date columns load as text, and `geolocation` has ~1M rows with many repeated zip codes - both handled in cleaning.

![ER diagram](docs/er_diagram.png)

## Stage 2 - Data quality analysis
**What:** audited the raw data without changing it (`notebooks/02_data_quality_analysis.ipynb`).

**How:** small reusable functions (`missing_report`, `count_outliers`, `check_primary_key`) are applied to every table:
missing values, exact duplicates, wrong data types, business-rule checks on dates / payments / categories / coordinates,
IQR outlier detection, primary-key uniqueness and foreign-key orphan checks. The notebook ends with an
issue -> decision table that drives the cleaning stage.

**Key results:**
- Missing values: `orders` (160 approval, 1,783 carrier and 2,965 delivery dates - mostly unfinished orders), 610 products without category info, comments in reviews.
- Duplicates: only `geolocation` (261,831 exact duplicate rows); `review_id` repeats 814 times and 551 orders have 2+ reviews.
- Invalid values: 166 carrier dates before the purchase date, 6 non-delivered orders with a delivery date, 8 delivered orders with no date, 3 `not_defined` payments, 2 payments with 0 installments, 42 coordinates outside Brazil, 2 categories with no translation, messy seller city names.
- Outliers: price (7.5%), freight (10.8%) and weight are right-skewed - real values, kept. Median delivery time is 10 days (max 209).
- All foreign keys between the core tables are intact (0 orphans).

## Stage 3 - Data cleaning
**What:** cleaned all 9 tables and saved them to `data/cleaned/` (`notebooks/03_data_cleaning.ipynb`, files not pushed).

**How:** one small function per table (`clean_orders`, `clean_products`, ...), each explained in a markdown cell before it.
A validation cell re-checks primary-key uniqueness, foreign-key orphans and impossible dates with `assert` statements.

| Problem | Decision |
|---|---|
| Dates stored as text | converted to datetime |
| 6 non-delivered orders with a delivery date, 166 carrier dates before purchase | set to NULL (impossible) |
| Unfinished orders without delivery dates | kept as NULL (real) |
| Several reviews for one order, repeated `review_id` | keep the latest review per order |
| 3 `not_defined` payments, 2 with 0 installments | dropped |
| 610 products without category | category `unknown`, numeric gaps filled with the median |
| Misspelled `lenght` columns | renamed to `length`; English category name added |
| Geolocation: 1,000,163 rows, 261k duplicates, 42 outside Brazil | one row per zip code (19k rows) |
| Messy seller cities (`sp / sp`, numbers) | lower-cased, text before `/` or `,`, numbers -> `unknown` |
| Price / freight / weight outliers | kept (real values) |
| `purchase_month` added to orders | simple monthly trends in SQL |

**Key results:** orders 99,441 (unchanged), payments 103,886 -> 103,881, reviews 99,224 -> 98,673 (one per order),
geolocation 1,000,163 -> 19,010 zip rows. All primary keys unique and all foreign keys intact, so the data loads into MySQL with constraints.

## Stage 4 - MySQL database (SQLAlchemy): schema and data loading
**What:** created the database tables from the ER diagram with primary/foreign key constraints and loaded the cleaned data.
Files: `sql/schema.sql`, `streamlit/database.py`, `scripts/load_to_database.py`.

**How:**
- `sql/schema.sql` has one `CREATE TABLE` per table (parents first) with PKs, FKs and `NOT NULL` rules.
- `database.py` reads `DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME` from `.env` with python-dotenv (never hardcoded),
  creates the database if needed and returns a SQLAlchemy engine (`mysql+pymysql://`).
- `load_to_database.py` runs the schema, loads the 9 cleaned CSVs in parent-to-child order with `DataFrame.to_sql`,
  then compares the row count of every table with its CSV and stops if anything differs.
- Safety net: if MySQL is unreachable (e.g. wrong password in `.env`), `get_engine()` prints a warning and uses a local SQLite file
  (`data/cart2insights_local.db`, git-ignored) with the *same* schema, so every later stage still runs. Fix `.env` and re-run the loader to switch to MySQL.

**Key results:** verified on MySQL 9.2 - all 9 tables load with foreign keys enforced and the row counts match the cleaned files
(customers 99,441 - orders 99,441 - order_items 112,650 - payments 103,881 - reviews 98,673 - products 32,951 - sellers 3,095 - geolocation 19,010 - categories 74).

## Stage 5 - SQL analysis
**What:** answered business questions with SQL (`sql/01_...sql` to `sql/07_...sql` and `notebooks/04_sql_analysis.ipynb`).

**How:** 31 queries, each starting with a `-- QUESTION:` comment, grouped by technique: SELECT/WHERE/ORDER BY, GROUP BY/HAVING,
joins (incl. LEFT JOIN), subqueries, CTEs, window functions (LAG, running SUM, RANK, ROW_NUMBER with PARTITION BY) and aggregations.
The notebook reads the `.sql` files and runs them through SQLAlchemy, so the SQL shown in the repo is exactly what ran.
Revenue = price + freight of delivered orders; a real customer = `customer_unique_id`.

**Key results:**
- About 96.5k delivered orders, ~R$15.4M revenue, average order value ~R$160, average review score 4.09.
- Revenue peaked in November 2017 (Black Friday, +54% vs October). Top categories: health_beauty, watches_gifts, bed_bath_table; the top 10 hold ~62% of revenue.
- SP, RJ and MG bring most revenue; SP alone has ~40k of 96k customers.
- Delayed orders average a review score of 2.57 vs 4.29 for on-time orders.
- Only 2,997 of 96,096 customers (3%) ordered more than once. Credit card carries 78% of the money.
- Lowest on-time delivery rates: Maranhao (80%), Ceara (85%), Bahia (86%).

## Stage 6 - Feature engineering
**What:** built the business features from the brief and saved them back to the database (`notebooks/05_feature_engineering.ipynb`).

**How:** the tables are read from the database with SQL, then one small function per feature table builds it with Pandas:

| Table | Features |
|---|---|
| `order_features` (99,441 rows) | total order value (price + freight), delivery days, delivery delay vs the estimated date, delayed flag, review score, main category (category of the most expensive item) |
| `customer_features` (96,096 rows) | order count, total spending, average order value, repeat-customer flag, first / last purchase |
| `seller_features` (3,095 rows) | seller revenue, seller order count, items sold, average item price, average review score |

The tables are written back with `to_sql`, so the EDA, the statistical tests and the dashboard all use the same numbers.

**Key results:**
- Validation: delivered revenue R$15,419,773.75 and 2,997 repeat customers match the SQL results exactly.
- Median delivery time is 10.2 days (mean 12.6, max 209.6); 8.1% of delivered orders arrived after the estimated date.

## Stage 7 - Exploratory data analysis (EDA)
**What:** charts and insights from data pulled **from SQL** (`notebooks/06_eda.ipynb`, saved charts in `docs/images/`).

**How:** three SQL queries (order features, an item-level join, payments + status) are loaded into Pandas. A small `label_chart()`
helper gives every chart a title and axis labels. Sections: univariate (status, payment, review score, top categories/states),
bivariate (delay vs review, value vs freight, delivery time by state), multivariate (state x delivery result heatmap, state bubble chart),
trend (monthly orders/revenue, weekday, hour), correlation (Pearson and Spearman heatmaps) and distribution (raw vs log, skewness, price boxplots).

**Key results:**
- 97% of orders are delivered; credit card is ~74% of payments; satisfaction is polarised (57.8% five-star, 11.5% one-star).
- Delayed orders average 2.56 review score vs 4.29 on time; the score falls from 4.4 (0-7 days) to about 2.3 (30+ days).
- Review score correlates most with delivery days (-0.33) and delay (-0.27), but hardly with order value (-0.04).
- SP receives orders in ~7 days (median); Para, Maranhao and Ceara wait 18-21 days.
- November 2017 (Black Friday) is the revenue peak; 2018 volume then stays at 6,000-7,000 delivered orders per month.
- Order value is strongly right-skewed (skewness ~9, mean R$160 vs median R$105): use medians or log scales.

![Delay vs review score](docs/images/eda_delay_vs_review.png)
![Monthly trend](docs/images/eda_monthly_trend.png)
![Delivery time by state](docs/images/eda_delivery_by_state.png)

## Stage 8 - Statistical analysis
**What:** three hypothesis tests, each following *hypothesis -> test choice -> assumption check -> p-value -> decision -> business insight*
(`notebooks/07_statistical_analysis.ipynb`, significance level 0.05).

| Test | Question | Assumption checks | Result |
|---|---|---|---|
| Independent t-test (Welch) | Do delayed orders get lower review scores? | independence, Shapiro-Wilk + CLT, Levene (unequal variances -> Welch), Mann-Whitney as a safety check | Reject H0, p < 0.001. Mean 2.56 (delayed) vs 4.29 (on time), Cohen's d = -1.21 (very large) |
| One-way ANOVA | Does order value differ across categories (26 categories with 500+ orders)? | skewed -> log transform, Levene, Kruskal-Wallis as a safety check | Reject H0, F = 386.5, p < 0.001, eta-squared = 0.098 (medium) |
| Chi-square | Is payment method linked to order status? | one row per order, rare statuses merged, all expected counts >= 5 | Reject H0, chi2 = 262.8, p < 0.001, but Cramer's V = 0.03 (negligible); voucher orders cancel more (2.8% vs ~0.5%) |

**Key results / business meaning:**
- Late delivery costs about 1.7 review points - the single clearest, strongest effect in the project.
- Category matters for spend (office furniture, watches, musical instruments are high-ticket; electronics and telephony are cheap) but explains only ~10% of the variation.
- Statistically significant is not the same as important: the payment-vs-status link is real but tiny, so effect sizes are reported next to every p-value.

![ANOVA categories](docs/images/stats_anova_categories.png)

## Stage 9 - Streamlit dashboard
**What:** an interactive dashboard connected to the database (`streamlit/app.py`, `queries.py`, `database.py`, `utils.py`).

**How:**
- `database.py` - connection (credentials from `.env`); `queries.py` - **all SQL** of the dashboard in one file; `utils.py` - cached query runner,
  number formatting and chart helpers; `app.py` - sidebar + one small function per page.
- Sidebar navigation with 6 pages: **Business Overview** (revenue, orders, customers, sellers, average order value, average review), **Sales**
  (monthly trend, revenue by category, top products, sales by state), **Customers** (distribution, spending, repeat vs new, top customers),
  **Sellers & Products** (top sellers, seller revenue, category performance, seller ratings), **Delivery** (delivery time, on-time vs delayed,
  by state, delay vs review) and **Customer Experience** (review distribution, by category, rating vs delivery time).
- Filters: purchase **date range**, **product category** and **customer state**. They are passed to the SQL as named parameters
  (`:start_date`, `:category`, ...) - never pasted into the SQL text - and `(:category = 'All' OR ...)` switches a filter off.
- `st.cache_resource` keeps one database engine; `st.cache_data` caches query results, so changing a filter re-runs only the queries that changed.
- Open a page directly with a link such as `http://localhost:8501/?page=Delivery`.

**Verification:** all six pages were tested with and without filters (no errors) and screenshots were taken from the running app.
The screenshots below were captured from the running app connected to **MySQL** (the sidebar shows which database is in use).

| | |
|---|---|
| ![Business Overview](docs/screenshots/01_business_overview.png) | ![Sales](docs/screenshots/02_sales.png) |
| ![Customers](docs/screenshots/03_customers.png) | ![Sellers and Products](docs/screenshots/04_sellers_and_products.png) |
| ![Delivery](docs/screenshots/05_delivery.png) | ![Customer Experience](docs/screenshots/06_customer_experience.png) |

## Stage 10 - Business insights, code guide and final README
**What:** [docs/insights.md](docs/insights.md) - 10 findings, each as Observation -> Interpretation -> Business Impact, plus 9 actionable recommendations;
[docs/CODE_GUIDE.md](docs/CODE_GUIDE.md) - what every notebook/script does, the data flow and the 15 most likely viva questions with answers;
and this README. All notebooks were re-run top to bottom and all six dashboard pages were tested before the final push.

# Setup and run

```bash
# 1. Clone and enter the project
git clone https://github.com/abhinav-v10/cart2insights.git
cd cart2insights

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows   (Mac/Linux: source .venv/bin/activate)

# 3. Install the packages
pip install -r requirements.txt

# 4. Put the 9 raw CSV files in data/raw/
```
```bash
# 5. Create your credentials file and put YOUR MySQL details in it (never commit .env)
copy .env.example .env          # Mac/Linux: cp .env.example .env

# 6. Run notebooks 01-03 (they read data/raw and create data/cleaned)
jupyter lab                     # or: jupyter nbconvert --to notebook --execute --inplace notebooks/0X_name.ipynb

# 7. Create the MySQL tables and load the cleaned data (MySQL server must be running)
python scripts/load_to_database.py

# 8. Run notebooks 04-07 (SQL analysis, feature engineering, EDA, statistics).
#    Notebook 05 creates the three feature tables that the dashboard needs.

# 9. Launch the dashboard
streamlit run streamlit/app.py       # opens http://localhost:8501
```
- The loader prints `Using database: MySQL` when the login works. If MySQL cannot be reached it prints a warning and uses a local
  SQLite file instead (so you can still see the results) - fix `DB_USER` / `DB_PASSWORD` in `.env` and re-run the loader to use MySQL.
- Open a dashboard page directly with `http://localhost:8501/?page=Delivery`.


# Key findings
(Full detail with interpretation and business impact: [docs/insights.md](docs/insights.md).)

1. **Late delivery is the biggest driver of unhappy customers.** Delayed orders (8.1%) score **2.56** vs **4.29** for on-time orders
   (t-test p < 0.001, Cohen's d = -1.21) and make up about a third of all 1-2 star reviews.
2. **Location matters.** São Paulo orders arrive in ~7 days (94% on time); Pará, Maranhão and Ceará wait 18-21 days (Maranhão only 80% on time).
3. **Sales grew fast.** Black Friday 2017 was the peak (about R$1.15M, +54% vs October) and volume stayed high afterwards.
   About 96.5k delivered orders gave ~R$15.4M revenue, average order value R$160, average review 4.1.
4. **Almost no repeat business.** Only 3.1% of customers ordered more than once.
5. **Concentration.** The top 10 categories hold ~62% of revenue; the top 10% of sellers hold ~67%; São Paulo has ~42% of orders.
6. **Category affects spending** (ANOVA p < 0.001, eta-squared 0.098) and **payment method is only weakly linked to order status**
   (chi-square p < 0.001 but Cramer's V = 0.03; voucher orders are cancelled more often).

![Delay vs review score](docs/images/eda_delay_vs_review.png)

# Recommendations
1. Make delivery estimates realistic in slow regions and warn customers proactively about late orders.
2. Monitor on-time delivery by state and carrier (Delivery page of the dashboard) and set service-level targets.
3. Add regional fulfilment/carrier partners for the north-east (MA, CE, BA, PA).
4. Plan capacity (carriers, seller stock) for Black Friday.
5. Launch a loyalty / re-engagement programme to lift the 3% repeat rate.
6. Support top sellers; put low-rated high-volume sellers on an improvement plan.
7. Improve packaging, delivery promises and listing data in weak categories (office furniture, unknown category).
8. Keep instalments for high-ticket items; audit the voucher cancellation process.
9. Add basket-building offers (bundles, free-shipping thresholds) for the 89% of single-item orders.

# Future improvements
- Customer segmentation (RFM + clustering) and a customer lifetime value estimate.
- A machine-learning model that predicts delivery delay or a bad review before it happens.
- Review text analysis (Portuguese NLP) to find the reasons behind 1-star reviews.
- Sales forecasting (time series) for capacity planning.
- Map visualisations (state/city level) and seller scorecards in the dashboard.
- Automated tests and a scheduled pipeline (e.g. cron / Airflow) that refreshes the database; deploy the dashboard (Streamlit Community Cloud or Docker).

# Demo
Add your screen recording / presentation link here after recording it.

## Author
**Abhinav V**
- GitHub: [abhinav-v10](https://github.com/abhinav-v10)
- LinkedIn: [abhinav-v-dev](https://www.linkedin.com/in/abhinav-v-dev/)
