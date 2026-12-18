# Finding jobs

Run rules (seniority, India only, caps) are in `skill_brain.md`. This file covers where jobs come from.

## Pick the source from the user's request

| The request contains | Mode |
|---|---|
| Nothing about a source (default), or a Google Doc URL | A. Google Doc to LinkedIn |
| "use Apify" | B. Apify |
| A CSV path, or "use the CSV" | C. CSV, then Apify when it runs out |
| Direct job links, with or without "referral" | D. Direct links only |

Use only the mode asked for. If it is unclear, ask before starting.

**Email (VERY IMPORTANT, see `skill_brain.md`):** mode D (referral links) uses `email_referral`; modes A, B, C (Google Doc / mass applying) use `email_mass_apply` (both in `get_config.py contact`). Same standard password for both.

## A. Google Doc to LinkedIn (default)
1. Open the doc: the URL in the request, else `get_config.py links --key job_doc`. If it asks for a sign-in that is not already active, stop and tell the user. Never enter an SSO or account password.
2. The doc body is drawn on a canvas, so its links have no DOM ref. Screenshot, click the LinkedIn link text by coordinates (`mousemove x y`, `mousedown`, `mouseup`), screenshot again, then click the URL in the small preview popup, which opens a new tab.
3. Never type, paste or echo the LinkedIn search URL (thousands of characters). Once the results tab is open, close the doc tab.
4. In LinkedIn's own filters, confirm the location is India; change it if not.
5. Screen results in compact groups by title, seniority and location before opening cards. The same company and title repeated across cities is one candidate. LinkedIn's card selectors change: read the left pane with `tools/browser_js/linkedin_list.js` (scrolls the list container and returns its text), reject on that text, then open only the survivors. For each survivor read the JD with `tools/browser_js/linkedin_jd.js` and verify the company shown in the right pane matches the card before trusting years (the pane can lag and show the previous job). Feed the JD text to `jd_screen.py`.
6. When the results run out, use the doc's other list links one at a time. After 10 rejects in a row or 15 minutes with no suitable role, move to the next list.

**Memory (mandatory, see "Memory limits" in `skill_brain.md`):** collect cards in batches, at most 2 keywords per `tools/browser_js/linkedin_guest_search.js` call, and read JDs with `tools/browser_js/linkedin_view.js` at most 10 ids per call. Write results to files under `.runs/<run>/`, print only survivors, and restart the browser session after each batch. Stop collecting once there are about 40 eligible roles; apply to those before scanning more.

## B. Apify (only when the request says so)
`.venv_claude/bin/python tools/discover_jobs_apify_api.py` (add `--test` for one small run). It spends the user's Apify credits: run it at most once per invocation and say so before running. It adds new India rows to `progress/job_apply_automation/jobs_dedup.csv`. Then work that file top to bottom.

## C. CSV, then Apify
Work the given CSV (else `jobs_dedup.csv`) top to bottom. Only when every row is handled and the cap is not reached, run Apify once as in B and continue with the new rows. The request to use a CSV authorizes that one fallback run. Never edit the input CSV.

## D. Direct links (referrals)
- The list is exactly the links given: no searching, no Apify, no replacements for failures. The cap is the number of links.
- Each link gets its own tailored one-page resume.
- Treat as referral applications when the user says so: answer "Were you referred?" with Yes and give the referrer name they supplied. If a form needs a name or code that was not given, ask before submitting that one.
- The tracker and seniority rules still apply. Report any link skipped for them so the user can decide.

## Every candidate, in every mode
1. `.venv_claude/bin/python tools/jd_screen.py --company "<company>" --title "<title>" --url "<url>" < jd.txt`. Only `OK` proceeds (it covers duplicate, cap, senior title, years and blocked hosts; for a bulk list, `batch_check.py`). `review years` in its notes means the JD is ambiguous (for example "3 to 5" next to "5+, or 3+ with a master's"): read the sentence and decide; the applicant has a master's, so "3+ with a master's" qualifies.
2. Apply the "Gates before tailoring" in `skill_brain.md` (CTC/salary blocker, entry gate) before any tailoring.
3. Follow the normal Apply route (company site, ATS or Easy Apply). If a LinkedIn posting is dead, web search it once, then mark it closed.
4. Identify the ATS from the destination host or visible branding, never from the employer name. Unknown counts as non-Workday.
5. If an account or CAPTCHA gate cannot be cleared safely, log it and move on before generating a resume.
6. Hand off: tailoring to a resume worker, then the form to the browser operator. Always pass `apply_email` (by mode) to both.

## After each result
- `submitted`: `.venv_claude/bin/python tools/applied_tracker.py record "<company>" "<title>" "<pdf>" submitted`, then `.venv_claude/bin/python tools/updates_job_counter.py`.
- `blocked` or `skipped`: `.venv_claude/bin/python tools/log_skip.py "<company>" "<title>" "<url>" "<reason>"` (never write `applied_jobs.csv` by hand). Skip rows are logged for CAPTCHA hosts too, once per company.
- End of run: `.venv_claude/bin/python tools/run_report.py` prints the table and skip counts for the final report.
- Close the ATS tab, then compact. Keep: RESULT lines, source mode and position, counts, cap, pending jobs, tab ledger. Never clear the conversation mid-run.
