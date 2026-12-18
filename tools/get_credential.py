#!/usr/bin/env python3
"""Look up one site's login in config/credentials.local.yaml.

  get_credential.py list                 site keys
  get_credential.py <site>               email and note, password hidden
  get_credential.py <site> --email <addr>   pick the entry for that email (mass vs referral)
  get_credential.py <site> --field password
      Prints the secret. Use ONLY inside $( ) so it never reaches a transcript:
      playwright-cli fill e5 "$(.venv_claude/bin/python tools/get_credential.py <site> --field password)" >/dev/null 2>&1
"""
import argparse
from config_loader import CREDENTIALS, load_yaml

ap = argparse.ArgumentParser()
ap.add_argument("site")
ap.add_argument("--field", choices=["email", "password"])
ap.add_argument("--email")
a = ap.parse_args()
sites = load_yaml(CREDENTIALS).get("sites", {})
if a.site == "list":
    raise SystemExit(print(" ".join(sites)))
entries = sites.get(a.site)
if not entries:
    raise SystemExit(f"no credentials for '{a.site}'. Run with 'list' to see site keys.")
pool = [e for e in entries if not a.email or e.get("email") == a.email]
if not pool:
    raise SystemExit(f"no '{a.site}' entry for {a.email}")
entry = next((e for e in reversed(pool) if e.get("current")), pool[-1])
if a.field:
    if not entry.get(a.field):
        raise SystemExit(f"'{a.site}' has no {a.field}")
    print(entry[a.field])
else:
    print(f"site: {a.site}\nemail: {entry.get('email') or '(use applicant email)'}\n"
          f"password: {'(set)' if entry.get('password') else '(none)'}\nnote: {entry.get('note', '')}")
