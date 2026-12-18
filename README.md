# Browser agent plus career automation (Claude Code + Playwright CLI)

A general browser-agent skill (`/browser_use`) plus vertical career automations: job applying (ready) and referral outreach (coming). Claude Code prompts, skills and small Python tools that tailor a one-page LaTeX resume per posting and fill applications through the Playwright CLI. Layout: `repo_brain.md`.

## Status
| Command | State |
|---|---|
| `/apply-ats-customize-job [apify \| jobs.csv \| links]` | Ready. Source jobs, tailor a resume per job, apply, track (cap 30 per run) |
| `/browser_use <task>` | Ready. Any browsing task with Playwright CLI, low tab/memory/token use |
| Referral automation (`skills/referral_reply_automation/`) | Skeleton only, coming in upcoming commits |

## Project structure
```
.
├── README.md
├── repo_brain.md                 layout and policy, read first
├── requirements.txt
├── .gitignore                    keeps config, resumes, run data and browser state private
├── .claude/commands/
│   ├── apply-ats-customize-job.md    /apply-ats-customize-job
│   └── browser_use.md                /browser_use
├── skills/
│   ├── playwright_browser_use.md     parent browser skill (Playwright CLI)
│   ├── job_apply_automation/         skill_brain.md is the index
│   │   ├── job_search_prompt.md, job_form_filler_prompt.md
│   │   ├── job_login.md, resume_refactor_prompt.md
│   │   ├── resume_base_latex/        empty *.example.tex templates (real resumes private)
│   │   └── resume_pdfs/              output, private
│   └── referral_reply_automation/    skeleton, coming soon
├── config/                       *.example.* templates (real *.local.*, .env private)
├── tools/                        Python helpers; browser_js/ holds run-code snippets
└── progress/                     CSV and YAML run state, private (only .gitkeep committed)
```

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

## Job sources and which email is used
Set both emails in `config/profile.local.yaml` under `contact`: `email_mass_apply` and `email_referral`. They are different on purpose, so referral applications stay separate from mass applying. Both accounts use the same standard password (kept in `credentials.local.yaml`), and both Gmail accounts must be signed in to the automation Chrome profile (for verification links and codes).

| You run | Source | Email used |
|---|---|---|
| `/apply-ats-customize-job` (default) | **Google Doc**: a doc you keep that holds links to your custom-filtered LinkedIn searches (one link per role keyword and filter set). Put its URL in `links.job_doc` of `profile.local.yaml`, or paste the URL after the command. Claude opens each link, screens the results, and applies | `email_mass_apply` |
| `/apply-ats-customize-job apify` | Apify job scraper (spends your Apify credits, needs `APIFY_TOKEN` in `config/.env`) | `email_mass_apply` |
| `/apply-ats-customize-job jobs.csv` | A CSV of jobs, then Apify when it runs out | `email_mass_apply` |
| `/apply-ats-customize-job <link> <link> ... referral` | **Referral links**: direct job links for roles where someone referred you. Applies only to those links, answers "Were you referred?" with Yes and the referrer name you give | `email_referral` |

Tips for the Google Doc: use a doc your Chrome profile can open without an SSO prompt, make each LinkedIn link a normal hyperlink (the agent clicks the link text and follows the preview popup), and set location filters in the LinkedIn search itself. For referral runs, include the referrer's name in your message so the form can be filled correctly.

## Privacy and safety
- Personal data lives only in `config/*.local.*`, `config/.env`, real `.tex` resumes, `progress/`, `resume_pdfs/` and browser state, all git-ignored.
- Before pushing: `git ls-files | grep -Ei 'local|\.env$|\.csv$|\.pdf$'` should list nothing.
- Runs submit real applications. Review the cap and rules in `skills/job_apply_automation/skill_brain.md`, and respect each site's terms of service.
