"""
02_clean.py
Reads the raw Jira download (data/raw/kafka_bugs.json), turns it into a clean,
flat table (one row per bug) and saves two CSV files to data/processed/:

    bugs_clean.csv      one row per bug, all KPI-ready columns
    bug_components.csv  one row per (bug, component) pair, because a bug can
                        belong to zero, one or several components

Run from the project root:  python scripts\02_clean.py
"""

import json
import os

import pandas as pd

RAW_PATH = "data/raw/kafka_bugs.json"
OUT_DIR = "data/processed"
CRITICAL_PRIORITIES = ["Blocker", "Critical"]   # our definition of a "critical" bug


# ---- Helper functions ---------------------------------------------------------

def get_name(obj):
    """Jira stores priority/status/resolution as {"name": "...", ...}.
    For open tickets some of these are null (None in Python), and None["name"]
    would crash, so return None instead."""
    return obj["name"] if obj else None


def count_reopens(issue):
    count = 0
    for history in issue["changelog"]["histories"]:
        for item in history["items"]:
            if item["field"] == "status" and item["toString"] == "Reopened":
                count += 1
    return count


# ---- Step 1: load the raw JSON -------------------------------------------------
with open(RAW_PATH, encoding="utf-8") as f:
    issues = json.load(f)                      
print("raw tickets loaded:", len(issues))


# ---- Step 2: flatten — one small dictionary per ticket -------------------------
rows = []
for issue in issues:
    fields = issue["fields"]
    rows.append({
        "key": issue["key"],
        "created": fields["created"],
        "resolved": fields["resolutiondate"],            
        "priority": get_name(fields["priority"]),
        "status": get_name(fields["status"]),
        "resolution": get_name(fields["resolution"]),     # e.g. Fixed, Duplicate, Won't Fix
        # components is a LIST of {"name": ...}. Clean EACH name (strip spaces,
        # lowercase so "Streams" and "streams" group together), then join with "; "
        "components": "; ".join(c["name"].strip().lower() for c in fields["components"]),
        "reopen_count": count_reopens(issue),
    })

df = pd.DataFrame(rows)                          
print("flattened shape (rows, columns):", df.shape)


# ---- Step 3: remove duplicate tickets ------------------------------------------
before = len(df)
df = df.drop_duplicates(subset="key")           
print("duplicates removed:", before - len(df))


# ---- Step 4: parse dates ---------------------------------------------------------
for col in ["created", "resolved"]:
    df[col] = pd.to_datetime(df[col], utc=True).dt.tz_localize(None)
# Missing resolved dates (open tickets) become NaT ("Not a Time"), pandas' empty date.


# ---- Step 5: standardise text columns ---------------------------------------------
df["priority"] = df["priority"].str.strip()                
df["status"] = df["status"].str.strip()
df["resolution"] = df["resolution"].str.strip()
df.loc[df["components"] == "", "components"] = "unassigned" 


# ---- Step 6: remove impossible rows -----------------------------------------------
impossible = df["resolved"] < df["created"]
print("impossible rows removed (resolved before created):", impossible.sum())
df = df[~impossible]                          


# ---- Step 7: add KPI-ready columns --------------------------------------------------
df["is_open"] = df["resolved"].isna()         
df["is_critical"] = df["priority"].isin(CRITICAL_PRIORITIES)
df["was_reopened"] = df["reopen_count"] > 0


df["resolution_days"] = (
    (df["resolved"] - df["created"]).dt.total_seconds() / 86400   # 86,400 seconds in a day
).round(2)

# Month labels for trend charts, e.g. "2019-01"
df["created_month"] = df["created"].dt.strftime("%Y-%m")
df["resolved_month"] = df["resolved"].dt.strftime("%Y-%m")       # NaN for open tickets


# ---- Step 8: build the bug-component table ------------------------------
# "clients; streams" -> two rows: (KAFKA-1, clients) and (KAFKA-1, streams).
# This lets SQL count bugs per component correctly without text matching.
bug_components = df[["key", "components"]].copy()
bug_components["component"] = bug_components["components"].str.split("; ")
bug_components = bug_components.explode("component")[["key", "component"]]


# ---- Step 9: save --------------------------------
os.makedirs(OUT_DIR, exist_ok=True)
df.to_csv(f"{OUT_DIR}/bugs_clean.csv", index=False)
bug_components.to_csv(f"{OUT_DIR}/bug_components.csv", index=False)


# ---- Step 10: quick report------------------------
print("\n--- clean data summary ---")
print("bugs:", len(df))
print("open bugs:", df["is_open"].sum())
print("critical bugs:", df["is_critical"].sum())
print("reopened bugs:", df["was_reopened"].sum())
print("date range:", df["created"].min(), "to", df["created"].max())
print("\nmissing values per column:\n", df.isna().sum())
print("\npriority counts:\n", df["priority"].value_counts(dropna=False))
print("\nresolution counts:\n", df["resolution"].value_counts(dropna=False))
print("\ntop 10 components:\n", bug_components["component"].value_counts().head(10))
print("\nsaved:", f"{OUT_DIR}/bugs_clean.csv", "and", f"{OUT_DIR}/bug_components.csv")