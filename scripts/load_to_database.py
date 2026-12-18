"""Create the database tables and load the cleaned CSV files into them.

Run from the project folder:   python scripts/load_to_database.py

Steps: 1) connect, 2) run sql/schema.sql, 3) load each cleaned CSV (parents first),
4) verify the row counts in the database match the CSV files.
"""
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_FOLDER / "streamlit"))
from database import database_name, get_engine  # noqa: E402  (import after the path change)

CLEAN_FOLDER = PROJECT_FOLDER / "data" / "cleaned"
SCHEMA_FILE = PROJECT_FOLDER / "sql" / "schema.sql"

# Parent tables must be loaded before the tables that point to them
LOAD_ORDER = ["geolocation", "customers", "sellers", "category_translation", "products",
              "orders", "order_items", "order_payments", "order_reviews"]

# Columns that must be read as dates
DATE_COLUMNS = {
    "orders": ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
               "order_delivered_customer_date", "order_estimated_delivery_date"],
    "order_items": ["shipping_limit_date"],
    "order_reviews": ["review_creation_date", "review_answer_timestamp"],
}


def read_sql_statements(file_path):
    """Read a .sql file and return a list of statements (comment lines removed, split on ';')."""
    lines = []
    for line in file_path.read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("--"):
            lines.append(line)
    statements = "\n".join(lines).split(";")
    return [statement.strip() for statement in statements if statement.strip() != ""]


def create_tables(engine):
    """Run schema.sql to (re)create all tables with their primary and foreign keys."""
    with engine.begin() as connection:
        for statement in read_sql_statements(SCHEMA_FILE):
            connection.execute(text(statement))
    print("Tables created from", SCHEMA_FILE.name)


def load_table(engine, table_name):
    """Read one cleaned CSV and insert all its rows into the matching database table."""
    df = pd.read_csv(CLEAN_FOLDER / (table_name + ".csv"), parse_dates=DATE_COLUMNS.get(table_name, []))
    df.to_sql(table_name, engine, if_exists="append", index=False, chunksize=5000)
    return len(df)


def verify_row_counts(engine, expected_counts):
    """Compare the number of rows in every database table with the CSV row count."""
    all_match = True
    with engine.connect() as connection:
        for table_name in LOAD_ORDER:
            in_database = connection.execute(text("SELECT COUNT(*) FROM " + table_name)).scalar()
            status = "OK" if in_database == expected_counts[table_name] else "MISMATCH"
            if status == "MISMATCH":
                all_match = False
            print(f"  {table_name:22s} csv={expected_counts[table_name]:>8,}  database={in_database:>8,}  {status}")
    return all_match


def main():
    """Create the tables, load all data and verify it."""
    engine = get_engine()
    print("Using database:", database_name(engine))
    create_tables(engine)

    expected_counts = {}
    for table_name in LOAD_ORDER:
        expected_counts[table_name] = load_table(engine, table_name)
        print("Loaded", table_name)

    print("Verification:")
    if verify_row_counts(engine, expected_counts):
        print("All tables loaded correctly.")
    else:
        sys.exit("Row counts do not match - check the messages above.")


if __name__ == "__main__":
    main()
