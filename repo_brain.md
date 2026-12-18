# Repo Brain

Single source of truth for the layout. Read this first, then open only what you need.

Claude Code automations for job applications (built) and referral outreach (skeleton). Job search targets India.

```
.
├── repo_brain.md
├── .gitignore, requirements.txt
├── config/                  *.example.* are committed; .env and *.local.* are private
├── README.md
├── .claude/commands/        apply-ats-customize-job, browser_use
├── skills/
│   ├── playwright_browser_use.md        universal browser skill
│   ├── job_apply_automation/            skill_brain.md is the index
│   │   ├── job_search_prompt.md, job_form_filler_prompt.md, job_login.md, resume_refactor_prompt.md
│   │   ├── resume_base_latex/           real .tex private, *.example.tex committed
│   │   ├── resume_pdfs/                 output, private
│   │   └── .runs/                       per-job work dirs, private
│   └── referral_reply_automation/       skeleton
├── tools/                   Python tools and browser_js/ snippets
├── progress/<skill>/        CSV and YAML state, private
└── archive/                 private: pre-refactor backup, old notes, retired files
```

## Commands
- `/apply-ats-customize-job`: Google Doc to LinkedIn run. Add "apify", a CSV path (Apify fallback) or referral job links to change the source.
- `/browser_use <task>`: any other browser task (scratch session by default, tab and memory limits).

## Python
`.venv_claude/bin/python tools/<name>.py`. Recreate with `python3 -m venv .venv_claude && .venv_claude/bin/pip install -r requirements.txt`.
Browser: `npm install -g @playwright/cli`. Resumes: `pdflatex`.

## Tools
| Tool | Role |
|---|---|
| `applied_tracker.py` | Dedupe check, submitted-only record |
| `batch_check.py` | Batch dedupe + 8-per-company cap |
| `updates_job_counter.py` | Rebuild `jobs_counter.yaml` |
| `get_config.py` | One section of the profile |
| `get_credential.py`, `set_credential.py` | Site logins |
| `config_loader.py` | Shared paths and config |
| `check_cap.py` | Optional single-company check |
| `discover_jobs_apify_api.py` | On request only, costs Apify credits; searches India |

## New machine
Copy each `config/*.example.*` to its real name (`env.example` to `.env`), fill it in, add the real resume `.tex` files.

## Policy
- No secrets or personal data in prompts, commands or tools. They live in `config/`.
- Keep state in `progress/` only. Update this file when files move.
- Before a push: `git ls-files` must show no `.local.`, `.env`, CSV, PDF or real `.tex`.
- Skip when scanning: `.playwright-mcp/`, `archive/`, `.venv_claude/`.

## Adding a skill
`skills/<name>/skill_brain.md`, a command in `.claude/commands/`, `progress/<name>/.gitkeep`, tools, and a line here.
