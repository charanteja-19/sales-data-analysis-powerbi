"""Step 3 - Exploratory analysis with Pandas: trends, customers, products, regions.

Run:  python src/analysis.py
Outputs:
  reports/figures/*.png          charts
  reports/sales_summary.xlsx     Excel report (one sheet per analysis)
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "processed" / "sales_clean.csv"
FIG_DIR = ROOT / "reports" / "figures"
XLSX = ROOT / "reports" / "sales_summary.xlsx"

sns.set_theme(style="whitegrid")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG_DIR / f"{name}.png", dpi=150)
    plt.close(fig)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEAN, parse_dates=["order_date"])

    # ---------- KPIs ----------
    kpi = pd.DataFrame(
        {
            "KPI": ["Total Sales", "Total Profit", "Profit Margin %", "Total Orders",
                    "Unique Customers", "Avg Order Value"],
            "Value": [
                df["sales"].sum(),
                df["profit"].sum(),
                df["profit"].sum() / df["sales"].sum() * 100,
                df["order_id"].nunique(),
                df["customer_id"].nunique(),
                df["sales"].sum() / df["order_id"].nunique(),
            ],
        }
    ).round(2)

    # ---------- Aggregations ----------
    monthly = df.groupby("year_month")[["sales", "profit"]].sum().reset_index()
    region = (df.groupby("region")[["sales", "profit"]].sum()
              .assign(margin_pct=lambda d: d["profit"] / d["sales"] * 100)
              .sort_values("sales", ascending=False).reset_index())
    category = (df.groupby("category")[["sales", "profit"]].sum()
                .assign(margin_pct=lambda d: d["profit"] / d["sales"] * 100)
                .sort_values("sales", ascending=False).reset_index())
    products = (df.groupby(["product", "category"])
                .agg(units=("quantity", "sum"), sales=("sales", "sum"), profit=("profit", "sum"))
                .sort_values("sales", ascending=False).reset_index())
    customers = (df.groupby("customer_id")
                 .agg(orders=("order_id", "nunique"), spent=("sales", "sum"), profit=("profit", "sum"))
                 .sort_values("spent", ascending=False).reset_index())
    segment = df.groupby("segment")[["sales", "profit"]].sum().reset_index()
    discount = (df.groupby("discount")
                .agg(orders=("order_id", "count"), sales=("sales", "sum"), profit=("profit", "sum"))
                .assign(margin_pct=lambda d: d["profit"] / d["sales"] * 100).reset_index())
    seasonality = df.groupby(["month", "month_name"])["sales"].sum().reset_index().sort_values("month")

    # Customer patterns: simple RFM-style view
    snapshot = df["order_date"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("customer_id").agg(
        recency_days=("order_date", lambda s: (snapshot - s.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("sales", "sum"),
    )
    rfm["segment"] = pd.cut(rfm["monetary"], bins=[0, rfm["monetary"].quantile(0.5),
                            rfm["monetary"].quantile(0.9), float("inf")],
                            labels=["Low value", "Mid value", "High value"])
    rfm_summary = rfm.groupby("segment", observed=True).agg(
        customers=("monetary", "count"), avg_spend=("monetary", "mean"),
        avg_frequency=("frequency", "mean")).round(2).reset_index()

    # ---------- Charts ----------
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(monthly["year_month"], monthly["sales"], marker="o", label="Sales")
    ax.plot(monthly["year_month"], monthly["profit"], marker="o", label="Profit")
    ax.set_title("Monthly Sales & Profit Trend")
    ax.set_xlabel("Month"); ax.set_ylabel("Amount (INR)")
    ax.set_xticks(range(0, len(monthly), 3))
    ax.set_xticklabels(monthly["year_month"][::3], rotation=45)
    ax.legend()
    save(fig, "01_monthly_trend")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.barplot(data=region, x="region", y="sales", ax=ax, color="#2a6fbb")
    ax.set_title("Sales by Region"); ax.set_ylabel("Sales (INR)")
    save(fig, "02_sales_by_region")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(data=products.head(9), y="product", x="sales", ax=ax, color="#2a9d8f")
    ax.set_title("Sales by Product"); ax.set_xlabel("Sales (INR)")
    save(fig, "03_sales_by_product")

    fig, ax = plt.subplots(figsize=(6, 4.5))
    sns.barplot(data=category, x="category", y="margin_pct", ax=ax, color="#e9a23b")
    ax.set_title("Profit Margin % by Category"); ax.set_ylabel("Margin %")
    save(fig, "04_margin_by_category")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.barplot(data=discount, x="discount", y="margin_pct", ax=ax, color="#c8553d")
    ax.set_title("Profit Margin % by Discount Level"); ax.set_xlabel("Discount"); ax.set_ylabel("Margin %")
    save(fig, "05_discount_vs_margin")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(data=seasonality, x="month_name", y="sales", ax=ax, color="#6a4c93")
    ax.set_title("Seasonality: Sales by Calendar Month"); ax.set_xlabel("Month"); ax.set_ylabel("Sales (INR)")
    save(fig, "06_seasonality")

    # ---------- Excel report ----------
    with pd.ExcelWriter(XLSX, engine="openpyxl") as xw:
        sheets = {
            "KPIs": kpi, "Monthly Trend": monthly, "By Region": region,
            "By Category": category, "By Product": products,
            "Top Customers": customers.head(50), "By Segment": segment,
            "Discount Impact": discount, "Customer Value": rfm_summary,
        }
        for name, frame in sheets.items():
            frame.round(2).to_excel(xw, sheet_name=name, index=False)
            ws = xw.sheets[name]
            for col in ws.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(width + 3, 30)

    # ---------- Console insights ----------
    best_region = region.iloc[0]
    best_product = products.iloc[0]
    peak = seasonality.sort_values("sales", ascending=False).iloc[0]
    print("KEY INSIGHTS")
    print(kpi.to_string(index=False))
    print(f"\nTop region        : {best_region['region']} ({best_region['sales']:,.0f})")
    print(f"Top product       : {best_product['product']} ({best_product['sales']:,.0f})")
    print(f"Peak sales month  : {peak['month_name']}")
    print(f"Margin at 30% disc: {discount.iloc[-1]['margin_pct']:.1f}%  vs  0% disc: {discount.iloc[0]['margin_pct']:.1f}%")
    print(f"\nSaved charts -> {FIG_DIR}\nSaved Excel  -> {XLSX}")


if __name__ == "__main__":
    main()
