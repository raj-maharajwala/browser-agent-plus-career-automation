#!/usr/bin/env python3
"""Append a skipped/blocked posting to failed_apply_job.csv (never applied_jobs.csv).
Usage: log_skip.py "<company>" "<title>" "<url>" "<reason>" [skipped|blocked]
"""
import csv, sys, datetime
from config_loader import PROGRESS

def main():
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    company, title, url, reason = sys.argv[1:5]
    status = sys.argv[5] if len(sys.argv) > 5 else "skipped"
    path = PROGRESS / "failed_apply_job.csv"
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["company", "title", "url", "reason", "status", "timestamp"])
        w.writerow([company, title, url, reason, status,
                    datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")])
    print(f"logged: {company} | {title} | {reason}")

if __name__ == "__main__":
    main()
