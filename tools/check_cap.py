#!/usr/bin/env python3
"""OPTIONAL (batch_check.py already covers this). Quick company-cap check against jobs_counter.yaml (max 8 distinct positions/company)."""
import sys, yaml

from applied_tracker import normalize
from config_loader import PROGRESS

YAML_PATH = PROGRESS / "jobs_counter.yaml"

def main():
    company = sys.argv[1]
    with open(YAML_PATH) as f:
        data = yaml.safe_load(f) or {}
    key = normalize(company)
    entry = data.get(key)
    count = entry["distinct_positions_applied"] if entry else 0
    print("OK" if count < 8 else "CAP_REACHED", count)

if __name__ == "__main__":
    main()
