# Browser agent plus career automation (Claude Code + Playwright CLI)

A general browser-agent skill (`/browser_use`) plus vertical career automations: job applying (ready) and referral outreach (coming). Claude Code prompts, skills and small Python tools that tailor a one-page LaTeX resume per posting and fill applications through the Playwright CLI. Layout: `repo_brain.md`.

## Status
| Command | State |
|---|---|
| `/apply-ats-customize-job [apify \| jobs.csv \| links]` | Ready. Source jobs, tailor a resume per job, apply, track (cap 30 per run) |
| `/browser_use <task>` | Ready. Any browsing task with Playwright CLI, low tab/memory/token use |
| Referral automation (`skills/referral_reply_automation/`) | Skeleton only, coming in upcoming commits |

## Steps after cloning
1. **Requirements:** Claude Code, Python 3, Node, `pdflatex` (TeX Live / MacTeX), Google Chrome.
2. **Install:**
   ```
   python3 -m venv .venv_claude && .venv_claude/bin/pip install -r requirements.txt
   npm install -g @playwright/cli
   ```
3. **Config** (all real files are git-ignored, never edit the `.example` ones):
   ```
   cp config/profile.example.yaml     config/profile.local.yaml
   cp config/credentials.example.yaml config/credentials.local.yaml
   cp config/env.example              config/.env      # APIFY_TOKEN, only for Apify mode
   ```
   Fill `profile.local.yaml` completely: identity, both apply emails, location, work authorization, education, experience, Q&A answers, salary, links, `browser.profile_dir`.
4. **Resumes:** in `skills/job_apply_automation/resume_base_latex/` copy each `resume_base_<general|workday>.example.tex` to `raj_maharajwala_resume_base_<general|workday>.tex` and paste your own one-page LaTeX resume into it. If you rename them, update the names in the prompts (instructions are in the template's header comment).
5. **Browser profile:** open Chrome with a dedicated profile, sign in to LinkedIn, Gmail (both apply emails), and the Simplify extension. Point `browser.profile_dir` at it.
6. **Run:** open the repo in Claude Code, then `/apply-ats-customize-job` (Google Doc to LinkedIn by default) or `/browser_use <task>`.

## Privacy and safety
- Personal data lives only in `config/*.local.*`, `config/.env`, real `.tex` resumes, `progress/`, `resume_pdfs/` and browser state, all git-ignored.
- Before pushing: `git ls-files | grep -Ei 'local|\.env$|\.csv$|\.pdf$'` should list nothing.
- Runs submit real applications. Review the cap and rules in `skills/job_apply_automation/skill_brain.md`, and respect each site's terms of service.
