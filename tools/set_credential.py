#!/usr/bin/env python3
"""Store a login. The password is the standard one (the `default` site's current password, which
is always the same by the user's instruction); never printed. Pass --random only to generate one.
Usage: set_credential.py <site> --email you@example.com [--note text]
"""
import argparse, os, secrets, string
from datetime import date
import yaml
from config_loader import CREDENTIALS, load_yaml

ap = argparse.ArgumentParser()
ap.add_argument("site")
ap.add_argument("--email", required=True)
ap.add_argument("--note", default="")
ap.add_argument("--random", action="store_true")
a = ap.parse_args()

SYMBOLS = "!@#$%*-_"
alphabet = string.ascii_letters + string.digits + SYMBOLS
while True:
    pw = "".join(secrets.choice(alphabet) for _ in range(20))
    if all(any(c in group for c in pw) for group in (string.ascii_lowercase, string.ascii_uppercase, string.digits, SYMBOLS)):
        break

data = load_yaml(CREDENTIALS) if CREDENTIALS.exists() else {}
if not a.random:
    cur = [e for e in data.get("sites", {}).get("default", []) if e.get("current")]
    if cur:
        pw = cur[0]["password"]
entries = data.setdefault("sites", {}).setdefault(a.site, [])
for e in entries:
    if e.get("email") == a.email:
        e.pop("current", None)
entries.append({"email": a.email, "password": pw, "note": a.note, "added": date.today().isoformat(), "current": True})
tmp = CREDENTIALS.with_suffix(".tmp")
with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
    yaml.safe_dump(data, f, sort_keys=False)
os.replace(tmp, CREDENTIALS)
print(f"stored new password for {a.site}")
