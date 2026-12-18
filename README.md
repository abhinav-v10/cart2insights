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
- [ ] Stage 2: Data quality analysis
- [ ] Stage 3: Data cleaning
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
# 5. Open the notebooks
jupyter lab
# Run notebooks/01_data_understanding.ipynb from top to bottom
```


## Author
**Abhinav V**
- GitHub: [abhinav-v10](https://github.com/abhinav-v10)
- LinkedIn: [abhinav-v-dev](https://www.linkedin.com/in/abhinav-v-dev/)
