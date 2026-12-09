"""
01_fetch_jira.py
Downloads all Apache Kafka bug tickets created 2019-2025 from the public
Apache Jira REST API and saves them, untouched, to data/raw/kafka_bugs.json.
Run from the project root:  python scripts\01_fetch_jira.py
"""

import json
import os
import time

import requests

# ---- Settings ---------------------------------------------------------------
URL = "https://issues.apache.org/jira/rest/api/2/search"
OUTPUT_PATH = "data/raw/kafka_bugs.json"
PAGE_SIZE = 100          # tickets per request
PAUSE_SECONDS = 1        # wait between requests, to be polite to a free public server

params = {
    "jql": 'project = KAFKA AND issuetype = Bug AND created >= "2019-01-01" '
           'AND created < "2026-01-01" ORDER BY created ASC',
    "fields": "created,resolutiondate,priority,status,components,issuetype,resolution",
    "expand": "changelog",   # include each ticket's status history (needed for reopen rate)
    "startAt": 0,
    "maxResults": PAGE_SIZE,
}

# ---- Fetch every page -----------------------------------------------------------
all_issues = []

while True:
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()              # stop with an error on 4xx/5xx
    data = response.json()

    page = data["issues"]
    all_issues.extend(page)
    print(f"fetched {len(all_issues)} / {data['total']}")

    params["startAt"] += PAGE_SIZE           # move to the next page

    # stop when we have everything, or the server sends an empty page
    if len(all_issues) >= data["total"] or len(page) == 0:
        break

    time.sleep(PAUSE_SECONDS)

# ---- Save the raw data ----------------------------------------------------------
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(all_issues, f)

# ---- Sanity checks ---------------------------------------------------------------
unique_keys = {issue["key"] for issue in all_issues}
truncated = [
    issue["key"] for issue in all_issues
    if issue["changelog"]["total"] > len(issue["changelog"]["histories"])
]

print("total reported by server:", data["total"])
print("collected:", len(all_issues))
print("unique keys:", len(unique_keys))
print("first ticket:", all_issues[0]["key"], all_issues[0]["fields"]["created"])
print("tickets with incomplete history:", len(truncated))
print("saved to", OUTPUT_PATH)