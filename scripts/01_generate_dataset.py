# ======================================================================
# MODULE 1: Synthetic Retail Dataset Generation  -  "Aurelia Jewels"
#
# What this script does:
#   1. Builds a product catalogue (39 products, 6 categories)
#   2. Builds a customer table (1,500 fictional customers)
#   3. Creates 8,000 sales transactions with seasonality + discounts
#   4. Calculates Revenue correctly
#   5. Deliberately adds a few data-quality problems (for Module 2)
#   6. Saves three CSV files into data/raw/
#
# How to run (from the project root folder, Retail-Sales-Analytics):
#   python scripts/01_generate_dataset.py
#
# All data is SYNTHETIC (randomly generated). No real customers.
# ======================================================================

from pathlib import Path

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------
# SECTION 1: SETTINGS
# ----------------------------------------------------------------------
SEED = 42                  # same seed -> same dataset every time you run
N_TRANSACTIONS = 8000      # number of sales rows (before injected duplicates)
N_CUSTOMERS = 1500         # number of fictional customers
START_DATE = "2023-01-01"
END_DATE = "2025-12-31"

# Work out folder locations relative to THIS file, so it runs from anywhere
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# The random number generator. Every random choice below uses this.
rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------------
# SECTION 2: PRODUCT CATALOGUE
# "share" = how popular the category is overall (all shares add up to 1)
# "price_range" = lowest and highest selling price in rupees
# ----------------------------------------------------------------------
CATALOGUE = {
    "Earrings": {
        "price_range": (299, 1499),
        "share": 0.30,
        "names": [
            "Classic Gold-Tone Jhumka Earrings",
            "Pearl Drop Stud Earrings",
            "Kundan Chandbali Earrings",
            "Oxidised Tribal Drop Earrings",
            "Crystal Solitaire Stud Earrings",
            "Gold-Tone Hoop Earrings",
            "Temple Design Jhumka Earrings",
            "Meenakari Dangler Earrings",
        ],
    },
    "Necklaces": {
        "price_range": (599, 3499),
        "share": 0.18,
        "names": [
            "Kundan Choker Necklace",
            "Pearl Layered Necklace",
            "Temple Haram Necklace",
            "Oxidised Statement Necklace",
            "Polki Bridal Necklace",
            "Minimal Chain Necklace",
            "Meenakari Necklace Set",
        ],
    },
    "Rings": {
        "price_range": (249, 1299),
        "share": 0.17,
        "names": [
            "Adjustable Floral Ring",
            "Solitaire CZ Ring",
            "Kundan Cocktail Ring",
            "Oxidised Statement Ring",
            "Pearl Knot Ring",
            "Stackable Band Ring Set",
            "Meenakari Finger Ring",
        ],
    },
    "Bracelets": {
        "price_range": (399, 1999),
        "share": 0.12,
        "names": [
            "Charm Bracelet",
            "Kundan Kada Bracelet",
            "Pearl Strand Bracelet",
            "Evil Eye Bracelet",
            "Tennis CZ Bracelet",
            "Oxidised Cuff Bracelet",
        ],
    },
    "Bangles": {
        "price_range": (499, 2499),
        "share": 0.13,
        "names": [
            "Lac Bangle Set",
            "Kundan Bangle Pair",
            "Meenakari Bangle Set",
            "Pearl Bangle Pair",
            "Oxidised Bangle Set",
            "Antique Gold-Tone Kada",
        ],
    },
    "Anklets": {
        "price_range": (299, 1299),
        "share": 0.10,
        "names": [
            "Beaded Anklet",
            "Ghungroo Anklet",
            "Silver-Tone Chain Anklet",
            "Pearl Anklet",
            "Oxidised Payal Pair",
        ],
    },
}

product_rows = []      # will hold one dictionary per product
popularity = []        # how likely each product is to be bought
product_number = 1

for category, info in CATALOGUE.items():
    low, high = info["price_range"]
    for name in info["names"]:
        raw_price = rng.uniform(low, high)
        # Round to a "retail-style" price ending in 49 or 99 (e.g. 649, 799)
        price = int(round(raw_price / 50) * 50) - 1
        product_rows.append(
            {
                "Product_ID": f"P{product_number:03d}",   # P001, P002, ...
                "Product_Name": name,
                "Category": category,
                "Selling_Price": price,
            }
        )
        # Popularity = category share split across its products,
        # times a random factor so some products sell more than others
        popularity.append(info["share"] / len(info["names"]) * rng.uniform(0.5, 1.5))
        product_number += 1

products_df = pd.DataFrame(product_rows)
popularity = np.array(popularity)
popularity = popularity / popularity.sum()      # make probabilities add up to 1

# ----------------------------------------------------------------------
# SECTION 3: CUSTOMERS
# (City, State, weight) - bigger weight = more customers from that city
# ----------------------------------------------------------------------
CITIES = [
    ("Mumbai", "Maharashtra", 14),
    ("Delhi", "Delhi", 14),
    ("Bengaluru", "Karnataka", 11),
    ("Hyderabad", "Telangana", 8),
    ("Chennai", "Tamil Nadu", 7),
    ("Kolkata", "West Bengal", 6),
    ("Pune", "Maharashtra", 6),
    ("Jaipur", "Rajasthan", 6),
    ("Ahmedabad", "Gujarat", 5),
    ("Lucknow", "Uttar Pradesh", 4),
    ("Surat", "Gujarat", 3),
    ("Chandigarh", "Chandigarh", 3),
    ("Indore", "Madhya Pradesh", 3),
    ("Kochi", "Kerala", 3),
    ("Bhopal", "Madhya Pradesh", 2),
    ("Patna", "Bihar", 2),
]
AGE_GROUPS = ["18-24", "25-34", "35-44", "45-54", "55+"]
AGE_WEIGHTS = [0.22, 0.38, 0.24, 0.11, 0.05]

city_weights = np.array([c[2] for c in CITIES], dtype=float)
city_weights = city_weights / city_weights.sum()
city_index = rng.choice(len(CITIES), size=N_CUSTOMERS, p=city_weights)

customers_df = pd.DataFrame(
    {
        "Customer_ID": [f"C{i:04d}" for i in range(1, N_CUSTOMERS + 1)],
        "Gender": rng.choice(["Female", "Male"], size=N_CUSTOMERS, p=[0.82, 0.18]),
        "Age_Group": rng.choice(AGE_GROUPS, size=N_CUSTOMERS, p=AGE_WEIGHTS),
        "City": [CITIES[i][0] for i in city_index],
        "State": [CITIES[i][1] for i in city_index],
    }
)

# ----------------------------------------------------------------------
# SECTION 4: ORDER DATES WITH SEASONALITY
# Each day gets a "weight". Heavier days are picked more often.
# ----------------------------------------------------------------------
# Festive/wedding season (Oct-Dec) is strongest; mid-year is weakest
MONTH_WEIGHT = {
    1: 0.90, 2: 1.00, 3: 0.90, 4: 0.95, 5: 0.95, 6: 0.80,
    7: 0.80, 8: 1.00, 9: 0.90, 10: 1.40, 11: 1.50, 12: 1.30,
}
# The business grows a little each year
YEAR_GROWTH = {2023: 1.00, 2024: 1.15, 2025: 1.30}

all_days = pd.date_range(START_DATE, END_DATE, freq="D")
day_weights = np.array(
    [
        MONTH_WEIGHT[d.month]
        * YEAR_GROWTH[d.year]
        * (1.15 if d.dayofweek >= 5 else 1.0)    # weekends sell ~15% more
        for d in all_days
    ]
)
day_probs = day_weights / day_weights.sum()

day_positions = rng.choice(len(all_days), size=N_TRANSACTIONS, p=day_probs)
order_dates = all_days[day_positions].sort_values()   # oldest order first

# ----------------------------------------------------------------------
# SECTION 5: TRANSACTIONS (product, customer, discount, quantity)
# ----------------------------------------------------------------------
product_choice = rng.choice(
    products_df["Product_ID"].to_numpy(), size=N_TRANSACTIONS, p=popularity
)
customer_choice = rng.choice(customers_df["Customer_ID"].to_numpy(), size=N_TRANSACTIONS)

# Discounts: more generous during the festive months (Oct and Nov)
DISCOUNT_LEVELS = [0, 5, 10, 15, 20, 25, 30]
P_DISCOUNT_NORMAL = [0.35, 0.15, 0.20, 0.12, 0.10, 0.05, 0.03]
P_DISCOUNT_FESTIVE = [0.15, 0.10, 0.15, 0.20, 0.20, 0.12, 0.08]

discount_normal = rng.choice(DISCOUNT_LEVELS, size=N_TRANSACTIONS, p=P_DISCOUNT_NORMAL)
discount_festive = rng.choice(DISCOUNT_LEVELS, size=N_TRANSACTIONS, p=P_DISCOUNT_FESTIVE)
is_festive_sale = np.isin(order_dates.month, [10, 11])
discount = np.where(is_festive_sale, discount_festive, discount_normal)

# Quantity: bigger discounts make customers buy more units
QTY_LEVELS = [1, 2, 3, 4]
P_QTY_NORMAL = [0.70, 0.20, 0.07, 0.03]
P_QTY_HIGH_DISCOUNT = [0.55, 0.28, 0.12, 0.05]

qty_normal = rng.choice(QTY_LEVELS, size=N_TRANSACTIONS, p=P_QTY_NORMAL)
qty_high = rng.choice(QTY_LEVELS, size=N_TRANSACTIONS, p=P_QTY_HIGH_DISCOUNT)
quantity = np.where(discount >= 20, qty_high, qty_normal)

transactions = pd.DataFrame(
    {
        "Order_ID": [f"ORD{i:06d}" for i in range(1, N_TRANSACTIONS + 1)],
        "Order_Date": order_dates.to_numpy(),
        "Product_ID": product_choice,
        "Customer_ID": customer_choice,
        "Quantity": quantity,
        "Discount": discount,
    }
)

# ----------------------------------------------------------------------
# SECTION 6: JOIN EVERYTHING INTO ONE SALES TABLE + CALCULATE REVENUE
# ----------------------------------------------------------------------
sales = transactions.merge(products_df, on="Product_ID", how="left")
sales = sales.merge(customers_df, on="Customer_ID", how="left")

# Revenue = price x quantity x (1 - discount%)
sales["Revenue"] = (
    sales["Selling_Price"] * sales["Quantity"] * (1 - sales["Discount"] / 100)
).round(2)

sales["Order_Date"] = sales["Order_Date"].dt.strftime("%Y-%m-%d")

COLUMN_ORDER = [
    "Order_ID", "Order_Date", "Product_ID", "Product_Name", "Category",
    "Selling_Price", "Quantity", "Discount", "Revenue",
    "Customer_ID", "Gender", "Age_Group", "City", "State",
]
sales = sales[COLUMN_ORDER]

# Sanity checks: the script stops with an error if any of these are false
assert sales["Order_ID"].is_unique, "Order_IDs must be unique"
assert sales.isna().sum().sum() == 0, "Clean data should have no missing values"
assert (sales["Quantity"] > 0).all(), "Quantity must be positive"
assert (sales["Selling_Price"] > 0).all(), "Price must be positive"

# Save reference numbers BEFORE we add problems. In Module 2, your cleaned
# data must reproduce exactly these numbers.
reference_revenue = sales["Revenue"].sum()
reference_orders = sales["Order_ID"].nunique()

# ----------------------------------------------------------------------
# SECTION 7: ADD DELIBERATE DATA-QUALITY PROBLEMS (for Module 2 practice)
# Real-world data is messy. We add a few typical problems so you can learn
# to find and fix them.
# ----------------------------------------------------------------------
raw = sales.copy()

# Problem 1: missing values (60 missing Age_Group, 40 missing Gender)
missing_age_rows = rng.choice(raw.index, size=60, replace=False)
missing_gender_rows = rng.choice(raw.index, size=40, replace=False)
raw.loc[missing_age_rows, "Age_Group"] = np.nan
raw.loc[missing_gender_rows, "Gender"] = np.nan

# Problem 2: inconsistent category names (25 all-lowercase, 25 with a trailing space)
messy_rows = rng.choice(raw.index, size=50, replace=False)
lowercase_rows = messy_rows[:25]
trailing_space_rows = messy_rows[25:]
raw.loc[lowercase_rows, "Category"] = raw.loc[lowercase_rows, "Category"].str.lower()
raw.loc[trailing_space_rows, "Category"] = raw.loc[trailing_space_rows, "Category"] + " "

# Problem 3: 30 exact duplicate rows
duplicate_rows = raw.sample(n=30, random_state=SEED)
raw = pd.concat([raw, duplicate_rows], ignore_index=True)
raw = raw.sort_values("Order_ID", kind="stable").reset_index(drop=True)

# ----------------------------------------------------------------------
# SECTION 8: SAVE THE FILES AND PRINT A SUMMARY
# ----------------------------------------------------------------------
raw.to_csv(RAW_DIR / "retail_sales_raw.csv", index=False)
products_df.to_csv(RAW_DIR / "products.csv", index=False)
customers_df.to_csv(RAW_DIR / "customers.csv", index=False)

print("=" * 60)
print("MODULE 1 COMPLETE - files saved in:", RAW_DIR)
print("=" * 60)
print(f"retail_sales_raw.csv : {raw.shape[0]} rows x {raw.shape[1]} columns")
print(f"products.csv         : {products_df.shape[0]} rows x {products_df.shape[1]} columns")
print(f"customers.csv        : {customers_df.shape[0]} rows x {customers_df.shape[1]} columns")
print()
print("First 5 rows of retail_sales_raw.csv:")
print(raw.head().to_string(index=False))
print()
print("Date range            :", sales["Order_Date"].min(), "to", sales["Order_Date"].max())
print("Problems added        : 60 missing Age_Group, 40 missing Gender,")
print("                        50 messy Category names, 30 duplicate rows")
print()
print("REFERENCE NUMBERS (what your cleaned data must match in Module 2):")
print(f"  Unique orders  : {reference_orders}")
print(f"  Total revenue  : Rs {reference_revenue:,.2f}")
