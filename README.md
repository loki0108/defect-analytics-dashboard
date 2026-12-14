# Defect Analytics Dashboard

End-to-end analysis of software defect data, from extraction to findings: **Python (pandas) → SQLite → SQL KPIs → Power BI**, built on 4,361 real bug tickets from Apache Kafka's public Jira.

![Dashboard overview](images/dashboard_overview.png)

## Problem
Quality teams need to know how fast defects are fixed, whether the backlog is under control, and where critical bugs come from. This project answers those questions for Apache Kafka bugs created between 2019 and 2025, using the same kind of Jira data a product quality team works with.

## Dataset
- **Source:** Apache Jira REST API (`issues.apache.org/jira`), project `KAFKA`, issue type `Bug`, created 2019-01-01 to 2025-12-31
- **Size:** 4,361 bugs, pulled on **9 Dec 2026** (the live data can change slightly over time)
- **Fields:** created/resolved dates, priority, status, resolution, components, and full status history (changelog) for reopen detection
- Raw data is not committed; `scripts/01_fetch_jira.py` re-downloads it.

## Pipeline
| Step | Script | What it does |
|---|---|---|
| 1. Fetch | `scripts/01_fetch_jira.py` | Paginates the Jira API (100 tickets/request), saves raw JSON; checks count, duplicate keys and changelog completeness |
| 2. Clean | `scripts/02_clean.py` | Flattens nested JSON, parses dates, removes duplicates and impossible rows, standardises names, counts reopens from status history, splits multi-component bugs into a bridge table |
| 3. Load | `scripts/03_load_sqlite.py` | Loads `bugs` (4,361 rows) and `bug_components` (5,261 rows) into SQLite |
| 4. KPIs | `scripts/04_run_kpis.py` + `sql/*.sql` | Runs 9 SQL queries, saves results to `outputs/kpis/` |
| 5. Check | `scripts/05_robustness_checks.py` | Compares mean vs median fix time to test findings for outlier effects |
| 6. Dashboard | `dashboard/defect_analytics.pbix` | Power BI report; every KPI cross-checked against the SQL output (PDF copy included) |

## KPI definitions
| KPI | Definition |
|---|---|
| **MTTR** | Mean days from created to resolved, **fixed bugs only** (`resolution = 'Fixed'`). Duplicates and won't-fix closures are not repairs, so they are excluded. |
| **Median TTR** | Median of the same. Reported alongside MTTR because fix times are heavily skewed. |
| **Critical** | Priority Blocker or Critical |
| **Open backlog** | Bugs created minus bugs resolved, as a running total per month (SQL window function) |
| **Reopen rate** | Bugs reopened at least once ÷ bugs resolved at least once |
| **Incoming / Resolved** | Bugs created / closed per month (any resolution) |

## Headline numbers
| Metric | Value |
|---|---|
| Total bugs | 4,361 |
| Open | 1,404 (32.2%) |
| Critical | 989 (22.7%) |
| MTTR / Median TTR | 120.2 / **14.9** days |
| Reopen rate | 5.2% (155 of 2,978) |

The mean is 8× the median: a typical bug is fixed in about 15 days, but a long tail of multi-year bugs inflates the average. Both are reported.

## Findings and recommendations

**1. Critical bugs are fixed 5× slower than Blockers, and slower than Major bugs.**
Median fix time: Blocker 6.3 days, **Critical 34.1 days**, Major 18.1 days (means: 38.4 / 180.4 / 138.1). Blockers get urgent handling; the Critical label does not.
→ *Recommendation:* set a response-time SLA for Critical bugs and review any Critical bug open for more than 30 days at triage.

**2. The backlog grew every year and has never been reduced.**
Open backlog rose from 39 (Jan 2019) to **1,488 (Dec 2025)**, and 35.8% of bugs reported in 2019 are still open. Incoming bugs nearly halved (866 in 2019 → 450 in 2025) and closures now roughly match arrivals, so the backlog has stopped growing but is not shrinking.
→ *Recommendation:* run a backlog clean-up (re-triage or close bugs older than two years) and track backlog age as a KPI.

**3. The `unit tests` component is the critical-bug hotspot.**
52.3% of its 235 bugs are critical (vs 22.7% overall), making up 12.4% of all critical bugs, and its median fix time is **55.5 days, 3.7× the overall median**. Filtering to Critical priority only, it is the largest single source (117 of 454). These are likely failing or flaky test tickets; the dataset has no titles to confirm this.
→ *Recommendation:* invest in test stability, e.g. quarantine flaky tests and assign owners.

*Also:* `mirrormaker` has the slowest median fix time (78.9 days, 5.3× overall). `core` looked slow by mean (176 days), but its median (22.7) is near typical: a few very old bugs inflate its average.

![Critical bugs view](images/dashboard_critical.png)

## Data caveats
- 31.6% of bugs have no component, so component findings cover the 68% that are tagged.
- 62% of bugs are "Major", Jira's default priority, so priority labels are noisy.
- Backlog and trends cover bugs created from 2019 onwards only.

## How to run
```bash
python -m venv venv
venv\Scripts\activate            # Windows
pip install -r requirements.txt
python scripts/01_fetch_jira.py
python scripts/02_clean.py
python scripts/03_load_sqlite.py
python scripts/04_run_kpis.py
python scripts/05_robustness_checks.py
```
Open `dashboard/defect_analytics.pbix` in Power BI Desktop (free, Windows), or view `dashboard/defect_analytics.pdf`.

## Tech stack
Python (requests, pandas) · SQLite · SQL (CTEs, joins, window functions: `SUM() OVER`, `LAG()`) · Power BI (DAX, data modelling)