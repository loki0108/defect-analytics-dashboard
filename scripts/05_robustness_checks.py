"""Compare mean vs median fix time, to check the MTTR findings aren't driven by outliers."""

import pandas as pd

bugs = pd.read_csv("data/processed/bugs_clean.csv")
components = pd.read_csv("data/processed/bug_components.csv")

fixed = bugs[bugs["resolution"] == "Fixed"]
print("overall: mean", round(fixed["resolution_days"].mean(), 1),
      "| median", round(fixed["resolution_days"].median(), 1))

print("\nby priority:")
print(fixed.groupby("priority")["resolution_days"]
      .agg(["count", "mean", "median"]).round(1))

print("\nby component (20+ fixed bugs):")
by_comp = (components.merge(fixed[["key", "resolution_days"]], on="key")
           .groupby("component")["resolution_days"]
           .agg(["count", "mean", "median"]).round(1))
print(by_comp[by_comp["count"] >= 20].sort_values("median", ascending=False))