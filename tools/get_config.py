#!/usr/bin/env python3
"""Print one section of config/profile.local.yaml, so agents load only what they need.
Usage: get_config.py <section|all|list> [--key a.b.c]
"""
import argparse
import yaml
from config_loader import PROFILE, load_yaml

ap = argparse.ArgumentParser()
ap.add_argument("section")
ap.add_argument("--key")
a = ap.parse_args()
data = load_yaml(PROFILE)
if a.section == "list":
    raise SystemExit(print(" ".join(data)))
if a.section != "all":
    if a.section not in data:
        raise SystemExit(f"no section '{a.section}'. Sections: {' '.join(data)}")
    data = data[a.section]
for part in (a.key.split(".") if a.key else []):
    try:
        data = data[int(part)] if isinstance(data, list) else data[part]
    except (KeyError, IndexError, ValueError, TypeError):
        raise SystemExit(f"no key '{a.key}'")
print(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000).strip())
