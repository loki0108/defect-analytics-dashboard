"""Run every query in sql/ against defects.db and save each result to outputs/kpis/.

Run from the project root: python scripts\04_run_kpis.py
"""

import glob
import os
import sqlite3

import pandas as pd

DB_PATH = "data/processed/defects.db"
OUT_DIR = "outputs/kpis"

os.makedirs(OUT_DIR, exist_ok=True)
conn = sqlite3.connect(DB_PATH)

for sql_path in sorted(glob.glob("sql/*.sql")):
    name = os.path.splitext(os.path.basename(sql_path))[0]
    with open(sql_path, encoding="utf-8") as f:
        result = pd.read_sql_query(f.read(), conn)

    result.to_csv(f"{OUT_DIR}/{name}.csv", index=False)

    # long monthly tables: show the first and last rows only
    shown = result if len(result) <= 15 else pd.concat([result.head(5), result.tail(5)])
    print(f"\n=== {name} ({len(result)} rows) ===")
    print(shown.to_string(index=False))

conn.close()
print(f"\nsaved all results to {OUT_DIR}/")