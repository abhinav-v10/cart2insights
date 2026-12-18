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
- [ ] Stage 4: MySQL database (SQLAlchemy) - schema and data loading
- [ ] Stage 5: SQL analysis
- [ ] Stage 6: Feature engineering
- [ ] Stage 7: Exploratory data analysis (EDA)
- [ ] Stage 8: Statistical analysis (t-test, ANOVA, chi-square)
- [ ] Stage 9: Streamlit dashboard
- [ ] Stage 10: Business insights, code guide and final README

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

## Folder structure (current)

```
cart2insights/
├── .env.example
├── .gitignore
├── README.md
├── data
│   ├── cleaned
│   │       (CSV files - not pushed to GitHub)
│   └── raw
│           (CSV files - not pushed to GitHub)
├── docs
│   ├── Cart2Insights _ Decoding E-Commerce Performance (1).pdf
│   ├── data_dictionary.md
│   └── er_diagram.png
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
├── sql
└── streamlit
```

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
# 5. Run the notebooks in order (they read data/raw and write data/cleaned)
jupyter lab
# notebooks/01_data_understanding.ipynb  ->  02_data_quality_analysis.ipynb  ->  03_data_cleaning.ipynb
```


## Author
**Abhinav V**
- GitHub: [abhinav-v10](https://github.com/abhinav-v10)
- LinkedIn: [abhinav-v-dev](https://www.linkedin.com/in/abhinav-v-dev/)
