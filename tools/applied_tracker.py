#!/usr/bin/env python3
"""CLI key-value tracker for jobs already applied to.

LinkedIn re-lists the same underlying ATS posting once per location, so
title-matching alone reopens postings already applied to. This tracks
(company, title) pairs in a CSV and answers with a single word so the
calling agent never has to read the file's contents into context.

IMPORTANT: Only store jobs which are submitted in this csv do not store any other skipped or error while application over here

Usage:
    python3 applied_tracker.py check <company> <title>
        -> prints APPLIED or NEW

    python3 applied_tracker.py record <company> <title> <resume> <status>
        -> appends a row, prints OK

"""

import csv
import os
import re
import sys
from datetime import datetime, timezone

from config_loader import PROGRESS

CSV_PATH = str(PROGRESS / "applied_jobs.csv")
FIELDS = ["company_key", "title_key", "company", "title", "resume", "status", "applied_at"]


COMPANY_SUFFIXES = {"inc", "incorporated", "llc", "corp", "corporation", "ltd", "co", "company", "plc", "group"}


def normalize(s: str) -> str:
    s = re.sub(r"[^a-z0-9 ]", "", s.lower())
    words = re.sub(r"\s+", " ", s).strip().split(" ")
    while words and words[-1] in COMPANY_SUFFIXES:
        words.pop()
    return " ".join(words)


def load_keys() -> set:
    if not os.path.exists(CSV_PATH):
        return set()
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return {(row["company_key"], row["title_key"]) for row in csv.DictReader(f)}


def check(company: str, title: str) -> None:
    key = (normalize(company), normalize(title))
    print("APPLIED" if key in load_keys() else "NEW")


def record(company: str, title: str, resume: str, status: str) -> None:
    # CRITICAL: applied_jobs.csv is submitted-only. A run on 2026-08-31 nearly wrote a
    # "skipped" row here because the caller followed job_search_prompt.md's old (wrong)
    # instruction to record every outcome. Enforced here now so that mistake cannot repeat
    # regardless of what any prompt file says: only "submitted" rows are ever persisted.
    if status != "submitted":
        print(f"SKIPPED_NOT_RECORDED (status={status!r} is not 'submitted' — applied_jobs.csv is submitted-only; nothing written)")
        return
    is_new = not os.path.exists(CSV_PATH) or os.path.getsize(CSV_PATH) == 0
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow({
            "company_key": normalize(company),
            "title_key": normalize(title),
            "company": company,
            "title": title,
            "resume": os.path.basename(resume),
            "status": status,
            "applied_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        })
    print("OK")


def main() -> None:
    if len(sys.argv) < 4:
        print("usage: applied_tracker.py check|record <company> <title> [resume] [status]", file=sys.stderr)
        sys.exit(1)

    cmd, company, title = sys.argv[1], sys.argv[2], sys.argv[3]
    if cmd == "check":
        check(company, title)
    elif cmd == "record":
        if len(sys.argv) < 6:
            print("usage: applied_tracker.py record <company> <title> <resume> <status>", file=sys.stderr)
            sys.exit(1)
        record(company, title, sys.argv[4], sys.argv[5])
    else:
        print(f"unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
