"""Step 2 - Load the clean data into SQLite and run the SQL analysis queries.

Run:  python src/load_to_sqlite.py
Output: data/processed/sales.db  and  data/processed/sql_results/*.csv
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "processed" / "sales_clean.csv"
DB = ROOT / "data" / "processed" / "sales.db"
QUERIES = ROOT / "sql" / "analysis_queries.sql"
OUT_DIR = ROOT / "data" / "processed" / "sql_results"


def split_queries(text: str):
    """Queries are separated by lines like:  -- name: top_products"""
    name, buf, out = None, [], []
    for line in text.splitlines():
        if line.strip().lower().startswith("-- name:"):
            if name and buf:
                out.append((name, "\n".join(buf)))
            name, buf = line.split(":", 1)[1].strip(), []
        elif name:
            buf.append(line)
    if name and buf:
        out.append((name, "\n".join(buf)))
    return out


def main() -> None:
    df = pd.read_csv(CLEAN)
    with sqlite3.connect(DB) as conn:
        df.to_sql("sales", conn, if_exists="replace", index=False)
        print(f"Loaded {len(df):,} rows into table 'sales' ({DB.name})")

        OUT_DIR.mkdir(exist_ok=True)
        for name, sql in split_queries(QUERIES.read_text()):
            result = pd.read_sql_query(sql, conn)
            result.to_csv(OUT_DIR / f"{name}.csv", index=False)
            print(f"\n=== {name} ===")
            print(result.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
