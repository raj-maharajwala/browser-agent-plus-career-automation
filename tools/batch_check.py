#!/usr/bin/env python3
"""Batch check company|title pairs (one per line, tab-separated) against
applied_jobs.csv dedupe and jobs_counter.yaml company cap in one call.
Usage: python3 batch_check.py <<< $'Company\tTitle\nCompany2\tTitle2'
Prints: STATUS<TAB>company<TAB>title  where STATUS in NEW, APPLIED, CAP
"""
import sys, os, re, csv, yaml

from config_loader import PROGRESS

CSV_PATH = str(PROGRESS / "applied_jobs.csv")
YAML_PATH = str(PROGRESS / "jobs_counter.yaml")

COMPANY_SUFFIXES = {"inc", "incorporated", "llc", "corp", "corporation", "ltd", "co", "company", "plc", "group"}

def normalize(s):
    s = re.sub(r"[^a-z0-9 ]", "", s.lower())
    words = re.sub(r"\s+", " ", s).strip().split(" ")
    while words and words[-1] in COMPANY_SUFFIXES:
        words.pop()
    return " ".join(words)

def load_keys():
    if not os.path.exists(CSV_PATH):
        return set()
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return {(row["company_key"], row["title_key"]) for row in csv.DictReader(f)}

def load_counter():
    if not os.path.exists(YAML_PATH):
        return {}
    with open(YAML_PATH) as f:
        return yaml.safe_load(f) or {}

def main():
    keys = load_keys()
    counter = load_counter()
    for line in sys.stdin:
        line = line.rstrip("\n")
        if not line.strip() or "\t" not in line:
            continue
        company, title = line.split("\t", 1)
        key = (normalize(company), normalize(title))
        if key in keys:
            print(f"APPLIED\t{company}\t{title}")
            continue
        entry = counter.get(normalize(company))
        count = entry["distinct_positions_applied"] if entry else 0
        if count >= 8:
            print(f"CAP\t{company}\t{title}")
            continue
        print(f"NEW\t{company}\t{title}")

if __name__ == "__main__":
    main()
