# ATS form filling

For the browser operator. Browser mechanics and tab budget: `skills/playwright_browser_use.md`. Truthfulness and consent rules: `skill_brain.md`.

You get: ATS vendor and evidence, company, title, tab, `apply_email`, and the exact per-job PDF path. Return one `RESULT:` line and nothing else.

## Memory (mandatory)
One operator handles one job and then ends. At most 2 tabs; close yours before returning. Save snapshots to files and grep them, never print a whole page. Return only the `RESULT:` line.

## Preflight: Simplify must be reachable (do this first, before changing anything on the form)
The Simplify extension is a hidden layer docked at the right of the page: it is not in `snapshot`/`find` and a default-size screenshot may not show it. Before the first form edit of the run (and after any sign-in), confirm you can reach "Autofill this page": `playwright-cli resize 1440 1100`, `screenshot`, read the right-hand panel, scroll the panel if the button is lower, and clear prompts above it. Only when you have seen the panel, run autofill, then adjust. If it cannot be reached after one retry, say so in the RESULT line and fill manually.

## Email (VERY IMPORTANT)
Use `apply_email` for every email field and the ATS account: referral links -> `email_referral`, Google Doc / mass applying -> `email_mass_apply`. Simplify and saved ATS profiles may hold the other address: correct it on every page before Next. Same standard password for both (`job_login.md`).

## Applicant data (load only what the page asks)
`.venv_claude/bin/python tools/get_config.py <section>`
Sections: `identity` `contact` `location` `immigration` `government` `demographics` `education` `experience` `qa` `facts` `salary` `links`.
India forms: authorized `Yes`, sponsorship `No`, phone code +91, notice period 15 days. Expected salary: give the range from `salary`; use the single number only when the field takes one number. Current CTC: follow the profile note. Address: omit the street unless required. Answer US-style demographic questions only if the form asks. Demographics not listed: choose "prefer not to disclose". Work experience descriptions: see "Work experience descriptions" below. Never write or condense them yourself.

## Each form page
1. Capture values the ATS already holds (saved answers are authoritative unless the profile contradicts them). Saved US address, phone, visa, sponsorship and salary values are out of date.
2. Simplify, exactly once per page or section: find it (hidden layer, see Preflight: usually by screenshot of the right-hand panel, not by snapshot; accessible name "Autofill this page" its label may read Apply, Autofill This Page or Run Autofill Again). Disabled means it is running: observe, do not call it absent. If the user already ran it on this page, that counts. If an overlay intercepts the click, collapse it or use one direct DOM click. If absent or incomplete, fill manually. Do not check its installation.
   **Always use Simplify for personal info, work experience and education (mandatory, user instruction 2026-12-15).** Never hand-type those sections when Simplify can fill them. The Simplify panel is docked on the right of the page and is invisible to `snapshot`/`find`: take a `screenshot` and read the panel. The "Autofill this page" button is sometimes lower down, so scroll the panel itself (mouse wheel over the right-hand panel) until you see it, and clear any prompt above it ("Review skills", "Please stay on this Workday page"). Keep the Workday page open until autofill completes, then verify the filled values against the Simplify profile. Fall back to manual entry only for fields Simplify left empty or got wrong, using the verbatim Simplify text.
3. Read required fields and current values once, fill independent fields together, correct Simplify's mistakes.
4. Attach the resume yourself on every page that has a resume field. Simplify's choice is always wrong. Remove extra generic attachments. Verify by byte size (`ls -l` against the size the ATS shows), not filename, since ATSs rename files.
5. Validate required fields once, then Next. Re-read only what failed. At most 2 full snapshots per page.

Workday pages usually run: My Information, My Experience, Education, Application Questions, Voluntary Disclosures, Self-Identification, Review. Most other boards use one page.
Searchable dropdowns (for example field of study): type, press Enter, then select from the list.
If Next is intercepted on Workday: evaluate `document.querySelector('[data-automation-id="pageFooterNextButton"]').click()`.

## Required-field probe (before the long form work)
Before filling anything, scan the first page of custom questions for **required** Current CTC / current or last salary / compensation fields. The profile has no answer: if required, return `RESULT: ... | skipped | current CTC required` at once (the orchestrator logs it). Optional: leave blank. Do not invent a figure and do not write "negotiable" into a numeric field. Expected CTC is fine: use the `salary` section.

## ATS playbooks (learned live, 2026-12-15)
- **Name:** use `identity` from `get_config.py identity`: given name = `first_name` plus `middle_name`, family name = `last_name`, on every ATS (Workday "Given Name(s)", Greenhouse first name). Never just the preferred name.
- **Workday (BlackRock, BMS):** create the account with `set_credential.py <site> --email <apply_email>`; the verification is an emailed link: `browser_js/gmail_verify_link.js` (no link printed). Field ids are `[id="name--legalName--firstName"]`, `[id="address--city"]` etc. (use `browser_js/workday_fields.js` to dump them, not `data-automation-id`). Dropdowns are `button[aria-haspopup=listbox]`; the Aadhaar/name acknowledgement is a listbox. Run Simplify "Autofill this page", then replace its generic resume: click the delete button of the listed Simplify file, upload the tailored PDF, and confirm one file only (97.4 KB tailored vs 97.5 KB generic: compare to `ls -l` bytes).
- **Phenom (Mastercard, Cisco):** no account. A long PDF name fails ("File name is too long"): upload the short copy `Raj_Maharajwala_Resume.pdf` kept in the job dir. Do not fill the "skills" textarea with a list unless it is a required free-text skills field. Optional SMS/WhatsApp consent stays unticked.
- **Bain (Avature-like):** School is a select2 autocomplete: type "University of Southern", wait about 3.5 s, then pick "University of Southern California (USC)" (use "(School not listed)" for Uka Tarsadia). Start the Required-field probe at "Job Specific Questions" (Current CTC is required there).
- **IBM:** IBMid account creation emails a 7-digit code into 7 separate boxes: `browser_js/gmail_enter_code.js` with `__LEN__=7`. If sign-in fails with `ERR_HTTP2_PROTOCOL_ERROR` three times, skip (login is broken, not fixable by retry).
- **Greenhouse:** dump fields with `browser_js/greenhouse_fields.js`. "Current or last annual salary" may be required: probe.
- **Free-text "visa/sponsorship" boxes:** answer "No sponsorship required; Indian citizen based in India." only where a text box is mandatory. Do not paste that into unrelated required textareas: check each required textarea's label (BlackRock got a stray answer).
- **File chooser blocks `run-code`:** when a Simplify or upload click opens a chooser, answer it with `playwright-cli ... upload <abs path>` before any `run-code`.
- **Simplify mouse clicks** are unreliable; after `resize 1440 1100` a `mousemove`/`mousedown`/`mouseup` at the button works. Verify once with a screenshot. After Simplify, count experience and education entries: delete duplicates it created.
- **Simplify must do Previous Employment too (user instruction 2026-12-16; Bayer/Workday run).** Never fill employment by hand and never add entries with DOM `eval` clicks: scripted "Add" clicks hit the wrong group (a stray Certification and Social URL entry appeared) and Simplify then stalled on "Autofilling this page..." right after its Resume/CV step, with employment still empty. What works: (1) wait for the first autofill on a freshly loaded page to finish (about 30-60 s) and do not touch the form meanwhile; (2) if the panel shows no progress for 2 minutes, click its stop square, then **refresh the page and run "Autofill This Page" again on the fresh load** (the user's confirmed fix); (3) if the page needs scrolling to reveal the employment section, scroll it into view before re-running; (4) after the run, count `workExperience` entries against the 5 on the Simplify profile and check no stray sections (Certifications, extra Social URLs) were added. Verified 2026-12-16: NXP and Bank of America (Workday, "Work Experience" section that already shows one blank entry) got all 5 entries from the first autofill with no help. Bayer (Workday, "Previous Employment" section that shows only an "Add" button) never got them: tried guest and signed-in, 5 pre-added entries and 1 pre-added entry, a stop, a refresh and a re-run, scrolling the section into view; each time Simplify filled education and languages and left employment empty or hung after Resume/CV. Do not repeat those experiments. Rule: if the employment section has only an Add button, run Simplify once, refresh and run once more; if employment is still empty, park the posting (log `simplify-no-employment`) and tell the user, who can run the refresh-and-Simplify step by hand. Never hand-type employment.
- **Never snapshot or grep a page after filling a password** (see `job_login.md`).

## Work experience descriptions (mandatory)
The saved Simplify profile is the source of truth for every ATS "Role Description" / "Responsibilities" field. The tailored one-page resume is deliberately shorter and is NEVER the source for these fields.
1. Read each job's description from the authenticated Simplify profile (Profile page, Work Experience, or the Edit Experience dialog's Description box). Do this once per application and keep the text in the job's work dir.
2. Paste it verbatim: every bullet, in order, one per line, no paraphrase, no dropped or merged bullets, no added tools or metrics. Compare bullet count and first words against Simplify before saving the page. If the ATS caps the length, trim whole words from the end of the last bullet only and say so in the RESULT line.
3. The same applies to titles, companies, locations and dates: copy them from Simplify, not from memory or from the resume header.
4. Never "improve" Simplify text to match the resume or the JD.
Past failure (2026-12-14, Amgen/Workday): descriptions were hand-written from the resume, so Meta had 3 condensed bullets instead of Simplify's 4 (the Metamate/Claude Code bullet was lost), and the other jobs were paraphrased too. Cause: the old rule said "from Simplify or the tailored resume" and the operator chose the resume and rewrote it.

## Links and websites (mandatory)
Load with `.venv_claude/bin/python tools/get_config.py links`. Placement on every ATS:
- LinkedIn (`linkedin_url`) goes in the Social Network / LinkedIn field (on Workday, "Social Network URLs") when the form has one, and then never in Websites. **Some Workday forms have no social media section at all: then add LinkedIn as an additional Websites entry (third, after GitHub and the Learnings doc).**
- Websites section: add two entries, in this order: (1) the GitHub URL from `links.websites`, (2) the Learnings doc from `websites` (the Google Sheets link). On Workday use "Add" under Websites once per entry, so you end with "Websites 1" and "Websites 2".
- If a form has only a single website field, use the GitHub link.
- Do not skip the Websites section just because it is optional; fill it on every page that offers it.
Past miss (2026-12-14, Amgen/Workday): only LinkedIn was filled and Websites was left empty.

## Open-ended questions
- Motivational ("Why this company?", "Tell us about yourself"): one concise paragraph from real experience and the posting. Plain spoken tone, contractions fine, no em dashes, no stock phrases ("I am passionate about", "moreover", "leverage", "delve").
- Technical or factual essays: do not fabricate. Leave optional ones blank. If required and not answerable from documented work, skip the posting.

## Login or verification
Only when a login wall appears, follow `job_login.md`. If the ATS says you already applied, do not submit; report it.

## Review and submit
Check each section for blank or wrong values, recheck the tracker, submit, and confirm a visible "application submitted" message. Then close the ATS tab and any temporary tabs.

## Checkpoint
Keep a one-line state per step in the job's work dir (`state.json`: page, autofill_done, resume_verified, next_action) and read it first after a compact.
