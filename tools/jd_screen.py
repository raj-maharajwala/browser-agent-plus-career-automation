#!/usr/bin/env python3
"""Screen a posting BEFORE tailoring or opening the apply form.

Usage:
  printf '%s' "$JD_TEXT" | .venv_claude/bin/python tools/jd_screen.py --company "BMS" --title "Analytics Engineer I" [--url URL]

Prints one line:  OK|SKIP<TAB>reason<TAB>notes
  SKIP: senior/staff/lead/principal/manager title, or minimum years >= 5, or
        a tracker duplicate/cap (batch_check logic), or a known blocked host (--url).
  OK:   proceed (notes may say 'review years' when the JD is ambiguous, or 'ctc-field' when the JD
        mentions current CTC/salary: open the apply form and check before generating a resume).
Exit code 0 for OK, 1 for SKIP.
"""
import argparse, re, sys
from batch_check import normalize, load_keys, load_counter

SENIOR = re.compile(r"\b(senior|sr\.?|staff|lead|principal|manager)\b", re.I)
BLOCKED_HOSTS = {
    "amazon.jobs": "CAPTCHA at account creation/submit",
    "lifeattiktok.com": "CAPTCHA at account creation/submit",
}
YEARS = re.compile(r"(\d{1,2})\s*(\+|plus)?\s*(?:(?:-|–|to)\s*(\d{1,2}))?\s*\+?\s*(?:years?|yrs?)\b", re.I)


def min_years(text):
    """Smallest 'minimum' years figure found near experience wording; None if none."""
    found = []
    for m in YEARS.finditer(text):
        ctx = text[max(0, m.start() - 80): m.end() + 80].lower()
        if not re.search(r"experience|exp\b|background|working|professional", ctx):
            continue
        found.append((int(m.group(1)), bool(m.group(2)), m.group(3)))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--company", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--url", default="")
    a = ap.parse_args()
    jd = sys.stdin.read()

    def out(ok, reason, notes=""):
        print(f"{'OK' if ok else 'SKIP'}\t{reason}\t{notes}")
        sys.exit(0 if ok else 1)

    for host, why in BLOCKED_HOSTS.items():
        if host in a.url:
            out(False, f"blocked host {host}", why)
    if SENIOR.search(a.title):
        out(False, "senior title", a.title)
    key = (normalize(a.company), normalize(a.title))
    if key in load_keys():
        out(False, "already applied")
    c = load_counter().get(normalize(a.company))
    if c and c.get("distinct_positions_applied", 0) >= 8:
        out(False, "company cap 8")

    yrs = min_years(jd)
    notes = []
    if yrs:
        lows = [y for y, _, _ in yrs]
        # every experience figure >= 5 and no figure < 5: hard skip
        if min(lows) >= 5:
            out(False, f"requires {min(lows)}+ years", "")
        if max(lows) >= 5:
            notes.append(f"review years {sorted(set(lows))}")
    if re.search(r"current\s+(ctc|salary|compensation)|last\s+(drawn|annual)\s+salary", jd, re.I):
        notes.append("ctc-field")
    out(True, "ok", "; ".join(notes))


if __name__ == "__main__":
    main()
