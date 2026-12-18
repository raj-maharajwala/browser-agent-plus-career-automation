# Job apply automation: skill brain

Entry point: `/apply-ats-customize-job [source]` (default Google Doc to LinkedIn; or "apify", a CSV path, or job links). Run everything from the repo root.
Python: `.venv_claude/bin/python tools/<name>.py` (written `py tools/<name>.py` below).

## Applicant location: India (since December 2026)

The applicant is an Indian citizen living in India and applies to jobs in India. For these: authorized to work `Yes`, sponsorship needed `No`. The US visa has expired: no US authorization, H-1B or STEM OPT answers apply.

- The profile overrides older answers saved in an ATS or in Simplify (US address, phone, visa, sponsorship, salary). Correct them on every form.
- Skip postings based outside India, including "remote" roles restricted to another country.
- Before a run, check `get_config.py all` for `TODO` and confirm the apply email for the mode (above). If any remain, or the resume header still shows a US location or phone, ask the user and do not submit anything.

## VERY IMPORTANT: applicant email depends on the run mode

| How the run started | Mode | Email to use everywhere |
|---|---|---|
| The user gave referral link(s) (direct links) | Referral (D) | `email_referral` (`get_config.py contact`) |
| Google Doc, Apify or CSV (mass applying, the default) | Mass apply (A, B, C) | `email_mass_apply` (`get_config.py contact`) |

- Decide this once at the start and pass `apply_email` to every worker. "Everywhere" means: the resume header, the ATS account (create or sign in), email fields on forms (correct Simplify's saved email), and the Gmail inbox read for verification codes.
- The account password is the same standard password for both emails and every ATS (`get_credential.py default --email <apply_email> --field password`). Create the account when none exists, no need to ask.
- Never mix them: a referral application with the work email, or a mass application with the referral email, is a defect. The referral email must match the one the referrer used.

## Multi-agent model

| Role | Count | Does | Browser | Model tier |
|---|---|---|---|---|
| Orchestrator (main session) | 1 | Reads the queue, dedupes, identifies the ATS, dispatches workers, is the only writer of progress files, compacts after each application | Only while no operator is running | Strongest |
| Resume-prep worker (`general-purpose` subagent) | 1 at a time | JD + ATS evidence + job dir in; one-page PDF + tailoring log out | Never | Strong |
| Browser operator (subagent, or the orchestrator) | exactly 1 | Fills and submits one application | Yes | Cheaper for mechanical steps, strong for field judgment |

Invoking the command authorizes these subagents. Before relying on a browser operator subagent, confirm once that it can reach the named browser session; otherwise the orchestrator fills forms itself, one at a time. Once an operator is running, the orchestrator does not touch the browser at all.

## Phase flow

1. Pick the source mode (`job_search_prompt.md`). For a CSV older than 2 weeks, say so and carry on.
2. Screen each candidate with `py tools/jd_screen.py --company C --title T [--url U] < jd.txt` (tracker duplicate, company cap, senior title, minimum years, blocked host in one call: `OK` or `SKIP<TAB>reason`). `batch_check.py` stays for bulk lists of titles.
3. Open the posting, read the JD, identify the ATS from the real Apply destination. **Run the gates below before any tailoring.**
4. Tailor one job at a time, browser-free. At most 2 unresolved prepared jobs at any time.
5. Apply sequentially, one fresh browser operator per job.
6. Recheck the tracker immediately before Submit. Count only a visible ATS confirmation.
7. Record, refresh the counter, close the tab, next row.

Worker return lines:
`RESUME_READY: <company> | <title> | <pdf path>`
`RESULT: <company> | <title> | <pdf> | submitted|blocked|skipped | <reason>`

## Gates before tailoring (cheapest first; a resume and an ATS account are wasted if a gate fails later)

Run 2026-12-15 wasted three resumes and two accounts (Bain, IBM, Take-Two) on blockers a 1-minute check would have found. Check in this order and log every skip with `py tools/log_skip.py "<company>" "<title>" "<url>" "<reason>"`:

1. `jd_screen.py` says `OK` (title, years, duplicate, cap, blocked host).
2. **Required-field blockers.** The profile has no current CTC or last salary (`get_config.py salary`: "if required, skip the posting"). If `jd_screen.py` prints `ctc-field`, or the ATS is known to ask for it (Bain "Job Specific Questions", Greenhouse "Current or last annual salary"), open the apply form to the first page that shows custom questions and look for a **required** current CTC / salary / "compensation" field **before** generating a resume or creating an account. Required and no documented answer: skip. Optional: leave blank.
3. **Entry gate.** CAPTCHA, an account wall whose login is known broken, or a login host with transport errors (IBMid `ERR_HTTP2_PROTOCOL_ERROR`, 3 tries, run 2026-12-15): skip before tailoring. For an account wall that works (Workday), only then tailor.
4. Location India confirmed on the posting itself, not only the search filter.

## Memory limits (mandatory: 8 GB Mac, ran out of memory 2026-12-15)

macOS reported 24 GB under both Claude and Chrome. The cause was not proven; the likeliest is one long-lived automation browser with a heavy LinkedIn tab.

1. Start of run: `py tools/mem_watch.py watch` with `run_in_background: true`. It logs to `.runs/mem.log` and closes the automation browser above 3 GB.
2. After each application: close its tab, then `py tools/mem_watch.py check`. Over the limit: `close` the session and reopen it. `HIGH-SWAP`: tell the user which of their apps to quit; never quit them yourself.
3. At most 2 subagents at once: 1 resume worker and 1 browser operator. No third.
4. Restart the browser session (`close`, then `open`) after each job-scan batch and after every 3 applications.
5. Keep one line per finished job in context. JD text, snapshots, logs and card lists stay in files; never print them whole.
6. If the browser closed mid-form, check the tracker and the ATS state before any retry (never submit twice).
7. After a run restarts, re-read the ledger, not old transcripts.

## Source volume (plan for the 30 target)

A single LinkedIn search rarely yields 30 eligible roles: the 2026-12-15 search gave about 12 usable of ~80 cards (rest: Amazon CAPTCHA, IBM duplicates, seniors, 5+ years, already applied). So:
- Screen cards in bulk first, reject by title/company/duplicate on the list text alone, and open JDs only for survivors. Bulk scripts run in small batches (see `job_search_prompt.md`).
- Count survivors early. If fewer than ~15 remain after two result pages, move on to the doc's other list links and to LinkedIn re-searches by title variant (Data Engineer, Analytics Engineer, ETL, BI Engineer, Data Platform, Associate, I/II levels) with `Past 24 hours` and `Past week`, before declaring the source exhausted.
- Do not stop at a checkpoint; report `STOPPED AT n/30` only after those fallbacks.

## Global run rules

- Goal and hard ceiling: 30 confirmed submissions, as ten batches of 3 confirmations. At most 8 positions per company. A different count stated by the user for a run replaces 30.
- **Seniority (mandatory, every mode):** never apply to a role that requires 5 or more years of experience (a minimum of 5+, such as "5+ years" or "5-8 years"), or to Senior, Staff, Lead, Principal or Manager titles. A range starting below 5 ("3-6 years") is allowed. Check the title first, then the JD, before tailoring.
- Target Data Engineer and Analytics Engineer titles and clear variants, unless the request names others or gives direct links.
- Location must be India.
- Always skip: tracker duplicate, company cap, missing required artifact, posting closed.
- In direct-link mode the cap is the number of links, and the 30 goal and replacement rules below do not apply.
- A skip or block on one posting never ends the run; replace it and keep going. A checkpoint or progress report is not a stopping point. Long, costly or large-context runs are not reasons to stop.
- Before stopping short of 30, recheck recoverable skips once (dead link, tool error, partial form, login gate). Then start the report with `STOPPED AT <n>/30: <why the source ran out>` and add skip counts by reason.
- Submit for real; do not stop at Review.
- Never more than 2 browser tabs (see the tab budget in `skills/playwright_browser_use.md`).
- Follow "Memory limits" below. They override speed.
- Access controls: never solve or bypass a CAPTCHA. Skip the posting.
- Uncertain submission: check the ATS state and tracker before any retry. Never click Submit twice.

## Truthful answers

Work experience, education and personal-info fields on every ATS come verbatim from the saved Simplify profile (see `job_form_filler_prompt.md`, "Work experience descriptions"); the tailored resume is never the source for them.
Use documented facts first (`py tools/get_config.py <section>`), then answers already saved in the ATS, then the saved Simplify Personal Info page.
For ordinary preference, motivation and low-risk questions, give a reasonable good-faith answer and continue. Relatives employed by the company: `No` unless a known fact contradicts it.
Never invent legal status, citizenship or U.S.-person status, work authorization, sponsorship need, age, criminal history, prior agreements, exact years of experience, credentials, tools or measured outcomes. If a truly required fact is undocumented, skip that posting. Web research helps interpret a question; it is not evidence about the applicant.

Required acknowledgements and certifications (including arbitration agreements): the applicant has authorized these. Read the notice, check that the certification is accurate, accept and submit without asking. Optional marketing or talent-network consents are a preference, not mandatory.

## Secrets

Logins only through `tools/get_credential.py` and `tools/set_credential.py`. Never print, echo or log a password or verification code. See `job_login.md`.
Slip on 2026-12-15: a `grep` over a snapshot printed a filled password field. After any `fill` of a password, never snapshot that page to stdout; save snapshots with `--filename` and grep only for non-password refs, or `eval` a specific non-password element.

## Run hygiene lessons (2026-12-15)

- Legal name comes from `get_config.py identity` (first + middle = given name, last = family, `preferred_name` only where asked). Verify on every ATS.
- Simplify's autofill has side effects: it replaces the uploaded resume with its generic one and can add duplicate experience entries. After autofill, always re-check the resume (delete the generic file, upload the tailored one, compare bytes) and count the experience/education entries. Never click the Simplify panel by stray coordinates mid-form.
- Resume workers have no web tool; they cannot research. Pass them the JD text and ATS evidence; accept a coverage near 75-80% when the JD is thin rather than re-running.
- Orchestrator memory: keep a one-line run ledger (`.runs/<run>/ledger.md`: submitted n/30, skips by reason, current source position, open tabs) and re-read it after a compact instead of re-deriving it.

## Known site behavior (check current state; these can change)

| Site | Behavior | Do |
|---|---|---|
| amazon.jobs, lifeattiktok.com | CAPTCHA at account creation or final submit | Skip early, before tailoring |
| Workday, iCIMS, Taleo | Account wall; some stored Workday passwords are stale | Check the gate before tailoring; use the `apply_email` account |
| Workday (BlackRock, BMS) | New account, then an email verification LINK; Simplify swaps in its generic resume; fields use `[id="..."]` not `data-automation-id` | `browser_js/gmail_verify_link.js`, then see "ATS playbooks" in `job_form_filler_prompt.md` |
| Phenom (Mastercard, Cisco) | No account wall; "File name is too long" on long PDF names | Upload the short-named copy `Raj_Maharajwala_Resume.pdf` from the job dir |
| Bain (Avature-like) | School is a select2 autocomplete; "Job Specific Questions" requires Current CTC | Gate 2: probe before tailoring; skip while CTC is not provided |
| IBM (careers.ibm.com) | IBMid; 7-digit emailed code in 7 boxes; login then failed with `ERR_HTTP2_PROTOCOL_ERROR` | Skip at the entry gate if a login attempt fails 3 times |
| Greenhouse (job-boards.greenhouse.io) | May require "Current or last annual salary" | Gate 2 |
| Workday (Bayer guest form) | Simplify skips or stalls on Previous Employment | Stop the run, refresh, re-run Autofill This Page; never hand-add entries (see "Simplify must do Previous Employment" in `job_form_filler_prompt.md`) |
| Workday (some tenants) | No social media section | Add LinkedIn under Websites (see `job_form_filler_prompt.md`) |
| Greenhouse | Simplify may redirect to My Greenhouse sign-in | Fill manually |
| Dayforce | Simplify breaks the modal wizard | Fill manually, no Simplify |
| Ashby | May show "already applied" | Check before tailoring |
| Any | Tracker covers India applications only; US history is in `archive/retired/us-setup/` | Trust an ATS "already applied" notice |

## Files

| File | Read when | By |
|---|---|---|
| `job_search_prompt.md` | Start of run | Orchestrator |
| `resume_refactor_prompt.md` | Tailoring | Resume workers only |
| `job_form_filler_prompt.md` | Filling a form | Browser operator only |
| `job_login.md` | A login wall appears | Browser operator only |
| `resume_base_latex/*.tex` | Tailoring (read-only) | Resume workers |
| `resume_pdfs/` | Final PDFs | Written by workers |
| `.runs/<run>/<job>/` | Per-job work dir and `tailoring_log.md` | Workers |

Outside this folder: `.claude/commands/apply-ats-customize-job.md`, `browser_use.md`, `skills/playwright_browser_use.md`, `config/`, `tools/`, `progress/job_apply_automation/`.

## Tools

| Tool | Use |
|---|---|
| `applied_tracker.py check\|record` | Core. Dedupe and submitted-only record |
| `batch_check.py` | Core. Batch dedupe + company cap |
| `updates_job_counter.py` | Core. Rebuild the counter after each confirmation |
| `get_config.py`, `get_credential.py`, `set_credential.py` | Core. Profile and logins |
| `jd_screen.py` | Core. One-call screen: title, years, duplicate, cap, blocked host, CTC mention |
| `log_skip.py` | Core. Append a skip to `failed_apply_job.csv` (use instead of hand-written CSV) |
| `mem_watch.py check\|watch` | Core. Memory guard (see Memory limits) |
| `run_report.py` | Core. Final-report table, `n/30` and skip counts by reason |
| `browser_js/*.js` | `run-code` snippets: LinkedIn list/JD scrape, Gmail link/code readers (no secret printed), Workday and Greenhouse field dumpers. Usage is in each file's header |
| `check_cap.py` | Optional, covered by `batch_check.py` |
| `discover_jobs_apify_api.py` | Only in Apify or CSV mode, or run by the user (costs Apify credits); searches India |

## Progress files (`progress/job_apply_automation/`)

| File | Columns | Writer |
|---|---|---|
| `applied_jobs.csv` | company_key,title_key,company,title,resume,status,applied_at | `applied_tracker.py record`, submitted only |
| `failed_apply_job.csv` | company,title,url,reason,status,timestamp | Orchestrator, for blocked or skipped rows |
| `jobs_counter.yaml` | company: distinct_positions_applied, positions | `updates_job_counter.py` |
| `jobs_dedup.csv` | company,title,posted,posted_at,n_postings,locations,required_years,experience_level,url,all_urls,job_id,slug | Discovery tool |
