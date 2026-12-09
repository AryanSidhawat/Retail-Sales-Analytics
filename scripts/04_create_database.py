import sqlite3
from pathlib import Path

import pandas as pd

# ---------- SECTION 1: file locations ----------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = PROJECT_ROOT / "data" / "processed"
DB_PATH = PROCESSED / "aurelia_jewels.db"

# ---------- SECTION 2: read the clean CSV files ----------
# Note: we do NOT use parse_dates here, so Order_Date stays as text like 2023-01-01.
# SQLite has no real date type, and text in YYYY-MM-DD format sorts correctly.
sales = pd.read_csv(PROCESSED / "retail_sales_clean.csv")
products = pd.read_csv(PROCESSED / "products.csv")
customers = pd.read_csv(PROCESSED / "customers.csv")

# ---------- SECTION 3: write the tables ----------
# if_exists="replace" means: running the script again rebuilds the tables.
conn = sqlite3.connect(DB_PATH)
sales.to_sql("sales", conn, if_exists="replace", index=False)
products.to_sql("products", conn, if_exists="replace", index=False)
customers.to_sql("customers", conn, if_exists="replace", index=False)

# ---------- SECTION 4: check what was saved ----------
cursor = conn.cursor()
print("Database saved:", DB_PATH)
print()
for table in ["sales", "products", "customers"]:
    count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"Table {table:10s}: {count} rows")

total = cursor.execute("SELECT ROUND(SUM(Revenue), 2) FROM sales").fetchone()[0]
print()
print("Total revenue from SQL:", total)
conn.close()