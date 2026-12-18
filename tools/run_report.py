#!/usr/bin/env python3
"""Final-report helper: submitted rows and skip counts by reason.
Usage: run_report.py [--since YYYY-MM-DD]   (default: day of the latest submission)
Prints a markdown table of submissions and 'skips by reason' counts, plus n/30.
"""
import csv, sys, datetime, collections
from config_loader import PROGRESS

def main():
    p = PROGRESS / "applied_jobs.csv"
    since = ""
    if p.exists():  # default: the day of the latest submission
        days = [(r.get("applied_at") or "")[:10] for r in csv.DictReader(open(p, encoding="utf-8"))]
        since = max(days) if days else ""
    if "--since" in sys.argv:
        since = sys.argv[sys.argv.index("--since") + 1]
    rows = []
    if p.exists():
        rows = [r for r in csv.DictReader(open(p, encoding="utf-8")) if (r.get("applied_at") or "") >= since]
    print("| Company | Title | Resume PDF | Status |\n|---|---|---|---|")
    for r in rows:
        print(f"| {r['company']} | {r['title']} | {r['resume']} | {r['status']} |")
    skips = collections.Counter()
    q = PROGRESS / "failed_apply_job.csv"
    if q.exists():
        for r in csv.DictReader(open(q, encoding="utf-8")):
            if (r.get("timestamp") or "") >= since:
                skips[r["reason"]] += 1
    print(f"\nSubmitted: {len(rows)}/30\n\nSkips by reason:")
    for k, v in skips.most_common():
        print(f"- {k}: {v}")
    if len(rows) < 30:
        print("\nBelow 30: start the report with `STOPPED AT <n>/30: <why the source ran out>`.")

if __name__ == "__main__":
    main()
