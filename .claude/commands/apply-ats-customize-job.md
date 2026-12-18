---
description: End-to-end job application agent with a per-job ATS-tailored resume (Google Doc and LinkedIn by default; Apify, CSV or direct referral links on request). Goal and hard cap 30 confirmed applications per run.
argument-hint: "[apify | jobs.csv | job links]"
---

Run a LIVE application run: submit for real. Invoking this command authorizes the subagents described in the skill brain.

Read first, from the repo root:
1. `skills/job_apply_automation/skill_brain.md` (run rules, roles, flow, tools)
2. `skills/playwright_browser_use.md`
3. `skills/job_apply_automation/job_search_prompt.md`

Hand the other prompts to the role that needs them: `resume_refactor_prompt.md` to resume workers, `job_form_filler_prompt.md` and `job_login.md` to the browser operator.

Request: `$ARGUMENTS`
Choose the job source from it using the mode table in `job_search_prompt.md`. Empty means Google Doc to LinkedIn.

Cap: 30 confirmed submissions (ten batches of 3), at most 8 per company, unless the user states otherwise for this run. With direct links, apply to just those.
Never apply to roles requiring 5+ years of experience.
Applicant email: referral links use `email_referral`; Google Doc / mass applying uses `email_mass_apply` (both from `get_config.py contact`; see the VERY IMPORTANT section in `skill_brain.md`). Same standard password for both.
Python: always `.venv_claude/bin/python tools/<name>.py`.
Memory: start `tools/mem_watch.py watch` in the background before opening the browser, and follow "Memory limits" in `skill_brain.md` (2 tabs, 2 subagents, small scan batches, browser restarts).

Final report: a table of company, title, resume PDF and status, plus skip counts by reason. Below 30, start with the `STOPPED AT <n>/30` line from the skill brain.
