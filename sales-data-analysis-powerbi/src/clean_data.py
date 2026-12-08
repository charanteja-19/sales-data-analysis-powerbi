"""Step 1 - Clean the raw sales data with Pandas.

Run:  python src/clean_data.py
Output: data/processed/sales_clean.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "sales_raw.csv"
CLEAN = ROOT / "data" / "processed" / "sales_clean.csv"


def clean(df: pd.DataFrame) -> pd.DataFrame:
    log = {"raw_rows": len(df)}

    # 1. Standardise column names -> snake_case
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # 2. Remove exact duplicates
    df = df.drop_duplicates()
    log["after_duplicates"] = len(df)

    # 3. Fix text columns (strip spaces, consistent Title Case)
    for col in ["region", "city", "category", "product", "segment", "ship_mode"]:
        df[col] = df[col].astype("string").str.strip().str.title()

    # 4. Parse dates
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d-%m-%Y", errors="coerce")

    # 5. Handle missing values
    df["region"] = df["region"].fillna("Unknown")          # keep rows, label them
    df = df.dropna(subset=["customer_id", "order_date"])   # cannot analyse without these
    log["after_missing"] = len(df)

    # 6. Remove invalid records
    df = df[(df["sales"] > 0) & (df["quantity"] > 0)]
    log["after_invalid"] = len(df)

    # 7. Feature engineering
    df["year"] = df["order_date"].dt.year
    df["month"] = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%b")
    df["quarter"] = "Q" + df["order_date"].dt.quarter.astype(str)
    df["year_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["profit_margin_pct"] = (df["profit"] / df["sales"] * 100).round(2)
    df["is_loss"] = df["profit"] < 0

    df = df.sort_values("order_date").reset_index(drop=True)

    print("Cleaning summary")
    for k, v in log.items():
        print(f"  {k:<18}: {v:,}")
    print(f"  final_rows        : {len(df):,}")
    return df


def main() -> None:
    raw = pd.read_csv(RAW)
    df = clean(raw)
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    print(f"Saved -> {CLEAN}")


if __name__ == "__main__":
    main()
