"""Load the clean CSVs into SQLite (data/processed/defects.db).

Tables: bugs (one row per bug), bug_components (one row per bug-component pair).
Run from the project root: python scripts\03_load_sqlite.py
"""

import sqlite3

import pandas as pd

DB_PATH = "data/processed/defects.db"

bugs = pd.read_csv("data/processed/bugs_clean.csv")
bug_components = pd.read_csv("data/processed/bug_components.csv")

conn = sqlite3.connect(DB_PATH)

# replace: rebuild tables on every run so re-running never duplicates rows
bugs.to_sql("bugs", conn, if_exists="replace", index=False)
bug_components.to_sql("bug_components", conn, if_exists="replace", index=False)

# UNIQUE index also makes the database reject duplicate bug keys
conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_bugs_key ON bugs(key)")
conn.execute("CREATE INDEX IF NOT EXISTS idx_bug_components_key ON bug_components(key)")
conn.commit()

for table, df in [("bugs", bugs), ("bug_components", bug_components)]:
    n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    status = "OK" if n == len(df) else "MISMATCH"
    print(f"{table}: {n} rows in database, {len(df)} in CSV -> {status}")

conn.close()
print("saved:", DB_PATH)