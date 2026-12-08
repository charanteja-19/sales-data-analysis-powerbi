"""Generate a realistic, intentionally messy sales dataset for the project.

Replace data/raw/sales_raw.csv with your own data if you have it.
Run:  python src/generate_sample_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "sales_raw.csv"
N_ROWS = 5000

REGIONS = {
    "North": ["Delhi", "Chandigarh", "Lucknow"],
    "South": ["Chennai", "Bengaluru", "Hyderabad", "Kakinada"],
    "East": ["Kolkata", "Bhubaneswar", "Patna"],
    "West": ["Mumbai", "Pune", "Ahmedabad"],
}
PRODUCTS = {
    # product: (category, unit_price, cost_ratio)
    "Laptop": ("Technology", 55000, 0.78),
    "Smartphone": ("Technology", 25000, 0.80),
    "Headphones": ("Technology", 3000, 0.60),
    "Office Chair": ("Furniture", 8000, 0.65),
    "Desk": ("Furniture", 12000, 0.70),
    "Bookshelf": ("Furniture", 6000, 0.68),
    "Notebook": ("Office Supplies", 120, 0.45),
    "Pen Set": ("Office Supplies", 350, 0.40),
    "Printer Paper": ("Office Supplies", 450, 0.55),
}
SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SHIP_MODES = ["Standard", "Express", "Same Day"]


def main() -> None:
    dates = pd.to_datetime("2023-01-01") + pd.to_timedelta(
        RNG.integers(0, 3 * 365, N_ROWS), unit="D"
    )
    region = RNG.choice(list(REGIONS), N_ROWS, p=[0.22, 0.34, 0.16, 0.28])
    city = [RNG.choice(REGIONS[r]) for r in region]
    product = RNG.choice(list(PRODUCTS), N_ROWS)
    category = [PRODUCTS[p][0] for p in product]
    price = np.array([PRODUCTS[p][1] for p in product], dtype=float)
    cost_ratio = np.array([PRODUCTS[p][2] for p in product])

    qty = RNG.integers(1, 8, N_ROWS)
    discount = RNG.choice([0, 0.05, 0.10, 0.20, 0.30], N_ROWS, p=[0.45, 0.2, 0.2, 0.1, 0.05])
    # seasonality: more sales in Oct-Dec
    season = np.where(pd.Series(dates).dt.month.isin([10, 11, 12]), 1.25, 1.0)
    sales = price * qty * (1 - discount) * season
    profit = sales - price * qty * cost_ratio

    df = pd.DataFrame(
        {
            "Order ID": [f"ORD-{100000 + i}" for i in range(N_ROWS)],
            "Order Date": dates.strftime("%d-%m-%Y"),
            "Ship Mode": RNG.choice(SHIP_MODES, N_ROWS, p=[0.6, 0.3, 0.1]),
            "Customer ID": [f"CUST-{RNG.integers(1000, 1800)}" for _ in range(N_ROWS)],
            "Segment": RNG.choice(SEGMENTS, N_ROWS, p=[0.5, 0.3, 0.2]),
            "Region": region,
            "City": city,
            "Category": category,
            "Product": product,
            "Quantity": qty,
            "Discount": discount,
            "Sales": sales.round(2),
            "Profit": profit.round(2),
        }
    )

    # ---- inject data-quality problems so the cleaning step has real work ----
    n = len(df)
    df.loc[RNG.choice(n, 60, replace=False), "Region"] = None            # missing
    df.loc[RNG.choice(n, 40, replace=False), "Customer ID"] = None       # missing
    df.loc[RNG.choice(n, 80, replace=False), "Region"] = "  south "      # bad spacing/case
    idx = RNG.choice(n, 50, replace=False)                               # inconsistent case
    df.loc[idx, "Category"] = df.loc[idx, "Category"].str.lower()
    df.loc[RNG.choice(n, 30, replace=False), "Sales"] = -999             # invalid
    df.loc[RNG.choice(n, 25, replace=False), "Quantity"] = 0             # invalid
    df = pd.concat([df, df.sample(70, random_state=1)], ignore_index=True)  # duplicates

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.sample(frac=1, random_state=7).to_csv(OUT, index=False)
    print(f"Saved {len(df):,} raw rows -> {OUT}")


if __name__ == "__main__":
    main()
