"""Run the whole pipeline in order:  python run_all.py"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).parent / "src"
STEPS = ["generate_sample_data.py", "clean_data.py", "load_to_sqlite.py", "analysis.py"]

for step in STEPS:
    print(f"\n>>> {step}")
    subprocess.run([sys.executable, str(SRC / step)], check=True)
print("\nAll steps finished. Load data/processed/sales_clean.csv into Power BI.")
