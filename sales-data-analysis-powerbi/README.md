# Sales Data Analysis & Power BI Dashboard

End-to-end sales analytics project: raw data is cleaned with **Python (Pandas)**, analysed with
**SQL** and **Excel**, and visualised in an interactive **Power BI** dashboard.

**Technologies:** Python, Pandas, SQL (SQLite), Excel, Power BI

> **Note on data:** `data/raw/sales_raw.csv` is a **synthetic dataset** produced by
> `src/generate_sample_data.py` (intentionally messy so the cleaning step has real work to do).
> To use your own data, replace that file with a CSV with the same columns and re-run the pipeline.

## What this project does
- Cleans raw sales data: removes duplicates, fixes inconsistent text, parses dates, handles missing
  values, drops invalid records, and creates features (year, quarter, profit margin, etc.).
- Analyses **sales trends**, **customer patterns**, **product** and **regional performance**.
- Loads the data into SQL and answers business questions with 11 queries (aggregations, CTEs, window functions).
- Exports an Excel summary report and PNG charts.
- Provides DAX measures and a build guide for an interactive Power BI dashboard (sales, profit,
  regions, products, KPIs).

## Project structure
```
sales-data-analysis-powerbi/
├── data/
│   ├── raw/sales_raw.csv                 # messy input data
│   └── processed/
│       ├── sales_clean.csv               # cleaned data (use this in Power BI)
│       ├── sales.db                      # SQLite database
│       └── sql_results/                  # query outputs (CSV)
├── src/
│   ├── generate_sample_data.py           # creates the sample dataset
│   ├── clean_data.py                     # Pandas cleaning
│   ├── load_to_sqlite.py                 # load data + run SQL queries
│   └── analysis.py                       # EDA, charts, Excel report
├── sql/analysis_queries.sql              # SQL analysis queries
├── powerbi/
│   ├── POWERBI_GUIDE.md                  # step-by-step dashboard build
│   └── dax_measures.dax                  # all DAX measures
├── reports/
│   ├── sales_summary.xlsx                # Excel report
│   └── figures/                          # charts (PNG)
├── run_all.py                            # runs the full pipeline
└── requirements.txt
```

## How to run
```bash
git clone https://github.com/YOUR-USERNAME/sales-data-analysis-powerbi.git
cd sales-data-analysis-powerbi
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python run_all.py
```
Then follow `powerbi/POWERBI_GUIDE.md` to build the dashboard from `data/processed/sales_clean.csv`.

## Data cleaning summary
| Step | Rows |
|---|---|
| Raw records | 5,070 |
| After removing duplicates | 5,000 |
| After removing missing customer IDs | 4,960 |
| After removing invalid sales/quantity | **4,905** |

## Key results (sample data)
- Total sales: about 230.6M, total profit: about 55.9M, profit margin: **24.2%**
- 4,905 orders from 800 customers; average order value about 47,000
- **South** is the top region; **Laptop** is the top product
- Sales peak in **October** (festive-season uplift)
- Heavy discounting hurts profit: margin is about **29% at 0% discount** but about **-1.6% at 30% discount**

## Skills demonstrated
Data cleaning, feature engineering, exploratory analysis, SQL (GROUP BY, CTEs, window functions),
Excel reporting, data visualisation, DAX and dashboard design in Power BI.

## Power BI dashboard
Add your dashboard screenshots to `powerbi/screenshots/` and show them here:
`![Dashboard](powerbi/screenshots/overview.png)`
