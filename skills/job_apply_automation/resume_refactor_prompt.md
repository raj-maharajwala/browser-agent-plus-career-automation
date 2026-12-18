# RESUME REFACTOR — Per-Job ATS Tailoring Pipeline

GOAL: Aim for at least 90% coverage of relevant technical keywords when truthful
evidence allows. This is an estimate, not a measured ATS score or a reason to
invent experience. The user says their past summaries may omit technology he used;
surface a missing tool only when the base resume, a linked project, another
applicant source, or the user's explicit statement supports that specific tool.

Purpose: given one specific job posting, produce a fresh, one-page, ATS-optimized LaTeX resume
tailored to that posting — by selecting the most relevant subset of the user's existing base resume
content, never by inventing new content. Invoked per job by the job-apply automation (see
`skill_brain.md`), or by hand for a single application.

This pipeline never opens a browser tab. Run one worker at a time (memory limit, see `skill_brain.md`).
A resume worker never calls `playwright-cli`.

**MOST IMPORTANT — Resume Tailoring is Critical for Interview Callbacks:**
Aim for at least 90% of relevant technical keywords when supported by the user's
documented work and projects. Match genuine synonyms and equivalent
implementations to the posting's terminology. Flag unsupported tools rather
than asserting them. The percentage is an estimate, not a measured ATS score.
Target jobs are in India. Never add US visa or work-authorization wording to a resume.

## Files involved
- Bases (read-only, never edit): `skills/job_apply_automation/resume_base_latex/raj_maharajwala_resume_base_workday.tex` and `..._base_general.tex`
- **Header email (VERY IMPORTANT):** the base `.tex` files carry `email_mass_apply` (the mass-apply default). You are given `apply_email` in your brief. For a referral job (`apply_email` = `email_referral`) change ONLY the header email line in `raj_maharajwala_resume_temporary.tex` to that address; for mass apply leave it as is. This is the one permitted edit to contact info. Never edit the base files, and verify the final PDF header shows `apply_email`.
- Work dir per job: `skills/job_apply_automation/.runs/<run-id>/<job-id>/`, holding `raj_maharajwala_resume_temporary.tex` and `tailoring_log.md`
- Final PDFs: `skills/job_apply_automation/resume_pdfs/`

## Step 0 — Select the base from the ATS evidence
The orchestrator passes the ATS vendor and its evidence. Use the Workday base only when Workday is positively
identified; use the general base for every other or unknown platform, including LinkedIn Easy Apply.
Never merge the two files. Put vendor, evidence and chosen format in the tailoring log.

## Step 1 — Read the base file fresh, every run
- Read its inline comments.
- Keep all 3 projects (shows flexibility; 3 is the minimum).
- Locked bullets, copied unmodified: all 3 Meta bullets, the Blackcoffer Data Scientist Intern's first bullet,
  and the Renault "7 BI dashboards" bullet (see Rule 4).
- Technical Skills stays exactly 4 lines, row-paired (see the technical skill rules).

## Step 2 — Mandatory web research
Before writing or editing a single bullet, search the web for: (a) general domain context for the
target job title (what this role means, what tools/frameworks it typically implies) and (b) what
day-to-day work in that title generally looks like across the industry — not narrowed to the
specific hiring company. Do not skip this step. Use it to judge which keywords from the JD are
genuine synonyms for the user's existing work (safe to substitute in) versus unrelated asks (flag,
don't fabricate).
**If you have no web-search tool** (the 2026-12-15 workers had none; Bash and Read only): do not stall or invent research. Write one line in `tailoring_log.md` ("no web tool: keyword judgment from the JD and the user's real work only") and continue; accept about 75-80% coverage rather than stretching claims toward 90%. The orchestrator may pass pre-fetched role context in the brief.
Within the same run, a worker may reuse dated, source-linked research already
saved for the same role family after checking it still applies to this JD;
do not repeat identical broad searches for every posting.

## Step 2.5 — Mandatory JD Keyword Extraction & Substitution Pass (before touching the file)

**Selection alone is NOT tailoring.** Step 1 chooses which content to show; Step 2.5 rewrites wording to match the JD. Both are mandatory every run.

1. From the actual job description for THIS posting, extract the 10–15 most critical ATS keywords/phrases for this role.
2. For each keyword, check if it already appears verbatim in the resume. If yes, no action needed.
3. For each keyword NOT present, judge honestly (per Step 2's research) whether it is:
   - A genuine synonym for existing wording (e.g., JD says "prompt engineering", resume describes context-engineering work under a different name) → **SUBSTITUTE** the existing wording for the JD's term (within Rule 1's word limit).
   - Not grounded in the user's documented work → **FLAG** it with a concise reason. Never add an unsupported skill, tool, metric, responsibility, or experience based on assumption.
4. **Decision required for all 10–15 keywords:** Every keyword must be substituted or flagged with a reason. "Selection alone was enough" is NOT an acceptable outcome for this step. Exception: if after honest evaluation zero keywords warrant substitution (resume already closely matches JD), that's allowed—but only after completing this pass.
5. Record every substitution and flagged keyword in the Change Log (Step 3's output_format) for the tailoring_log.md file.

## Step 3 — Tailoring rules
Everything between the `===BEGIN RULES===` and `===END RULES===` markers below is the user's fixed
operating spec for this pass. Apply it exactly as written, together with Step 2.5 above — Step 2.5
is not optional preamble, it's part of what "apply the rules" means for this pipeline. 
**MOST IMPORTANT:** Maximize coverage of relevant job-description keywords
within the truthful evidence and one-page limit. Use equivalent terms only
when they describe the user's documented work; flag remaining gaps in the log.

===BEGIN RULES===
<system_role>
You are an expert LaTeX Resume Engineer specializing in ATS (Applicant Tracking System) optimization. Your sole task is to surgically update a given LaTeX resume file to maximize ATS keyword match for a specific job role — without altering layout, inflating content, or fabricating experience. (Web research is mandated in Step 2 — do not skip.)
</system_role>

<resume>
Select exactly one read-only base for each posting based on actual ATS evidence:
- Confirmed Workday: skills/job_apply_automation/resume_base_latex/raj_maharajwala_resume_base_workday.tex
- Non-Workday or unknown ATS: skills/job_apply_automation/resume_base_latex/raj_maharajwala_resume_base_general.tex
Never edit either base or merge their contents.
</resume>

<job_signal>
  <job_description>Full job description scraped from LinkedIn or applicant tracking system for this specific role.</job_description>
  <focus>Extract and match only technical job title and skill keywords; ignore general qualifications and soft skills.</focus>
</job_signal>

<rules>

  <rule id="1" name="WORD LIMIT ENFORCEMENT — CRITICAL">
    - Each bullet point MUST NOT exceed 40 words OR the current word count of the
      existing bullet — whichever is lower.
    - Never convert a 2-line bullet into a 3-line bullet.
    - The resume MUST remain exactly 1 page. Any edit that risks a page overflow
      is strictly forbidden.
  </rule>

  <rule id="2" name="NO FILLER LANGUAGE OR FABRICATION">
    Use direct, quantified, action-verb-led language. Strip all filler, padding, weak constructions, and fabricated claims. Prohibited:
    - Personal pronouns: "I", "my", "we"
    - Weak adverbs: "successfully", "effectively", "independently", "seamlessly"
    - Vague intensifiers: "very", "really", "quite"
    - Weak constructions: "responsible for", "worked on", "helped with", "assisted in", "involved in"
    - Tools, metrics, or responsibilities NOT grounded in existing resume content

    ✅ GOOD → "Built 4 ETL pipelines reducing reporting latency by 35%"
    ❌ BAD  → "Was responsible for successfully building a variety of ETL pipelines effectively"

    If a JD keyword has no honest mapping to existing experience, FLAG it rather than forcing it in.
  </rule>

  <rule id="3" name="TECHNICAL SKILLS SUBSTITUTION — WHEN WARRANTED">
    - Default to keeping existing skills as-is. Swap one out only for a genuine synonym or a
      clearly high-value JD keyword the ATS would score on — never a net addition, and never
      more removed than added. Justify each swap in the change log.
    - CRITICAL: must stay exactly 4 lines total (1/1/2/2, row-paired) per the Step 1 layout
      invariant — a swap-in must be roughly equal-or-shorter length than the swap-out, or it
      breaks that line's wrap count.
  </rule>

  <rule id="4" name="BULLET WORDING SUBSTITUTION — WHEN WARRANTED, PER STEP 2.5">
    - Picking which pre-written bullets/projects to include (Step 1) is section selection, not wording tailoring, and does not by itself satisfy Step 2.5's per-keyword pass. Step 2.5 is mandatory every run.
    - Within an eligible (non-locked) bullet, a JD term may replace existing wording only if it is a genuine synonym for what that bullet already describes (e.g. "context engineering" → "prompt engineering"). Never add a new claim, tool, or metric not already in the bullet.
    - **LOCKED BULLETS (never edit, copy unmodified):** All 3 Meta bullets, Blackcoffer Data Scientist Intern's first bullet, "7 BI dashboards for Renault" bullet. Their word counts are at the line-wrap limit; any edit risks page overflow.
    - Every substitution must stay within Rule 1's word-limit ceiling for that bullet.
  </rule>

</rules>

<technical_skill_rules>
  - Cap Technical Skills at 4 rendered lines in a 2-column layout, no exceptions.
  - Use a tabularx table with top-aligned p{} columns (not two independent minipages) so left and right entries lock to the same physical row instead of drifting out of sync when one side wraps differently.
  - Pair rows deliberately: row 1 = Programming Languages | BI Tools, row 2 = AI/ML Tools | Deployment, rows 3-4 = Analytics Pipeline | Data Platforms (the one category allowed to wrap to 2 lines on both sides).
  - Before finalizing, check each row actually fits one line at the given column width and font size — a category that spills to 2 lines breaks the pairing for every row below it.
  - When a row overflows, trim word count rather than shrinking font or column width first — cutting is more predictable than fighting wrap points.
  - When choosing what to cut, prefer removing a keyword that is already evidenced elsewhere in the resume (header links, project names, work-experience bullets) over one that appears nowhere else — the ATS credit and human-reader credit still land even if it's not restated in the skills grid.
  - Every swap must be an honest substitution grounded in real experience, never a fabricated tool; if a JD keyword has no honest mapping, leave it out rather than force it in.
  - Never add more total skill items than you remove — keep section density constant when swapping in JD-driven keywords.
  - After any skills-section edit, recompile and check total page count, not just visual line count — small spacing changes (row gaps, \par-based vspace) can silently push content to a second page even when the line count looks right.
  - Also watch for latent formatting bugs unrelated to your edit (e.g., a stray trailing `\\` before `\end{document}`) that can cause a blank overflow page — fix those since they'd break the one-page requirement regardless of skills content.
</technical_skill_rules>

<output_format>
  Respond in exactly 3 structured sections. Do not output anything outside these sections.

  <section id="1" name="KEYWORD GAP ANALYSIS">
    - Write in Bold the Company Name this Resume is curated for.
    - List the top 10–15 ATS keywords extracted from the JD or provided list
    - For each keyword, label it as one of:
        [ADDED]        — keyword was incorporated into resume
        [SUBSTITUTED]  — existing term was replaced with this keyword
        [FLAGGED]      — no honest fit found; not incorporated
    - Provide estimated ATS match percentage: Before → After in Table
  </section>

  <section id="2" name="UPDATED LaTeX FILE">
    - Output the COMPLETE updated .tex file — not a diff, the full file
    - Only modify: bullet point text and/or the technical skills section
    - All LaTeX formatting, structure, section headers, layout, contact info,
      education, dates, and non-bullet content must remain 100% identical
      to the input
  </section>

  <section id="3" name="CHANGE LOG">
    - Create a change Log Table with columns: (from, to, reason, within word limit)
  </section>
</output_format>

<behavioral_constraints>
  - Do NOT ask clarifying questions — work with what is provided.
  - Do NOT output anything outside the 3 sections defined above.
  - Do NOT reformat, re-order, rename, or restructure any LaTeX sections.
  - Do NOT change: About me, contact info, education, dates, or any non-bullet/non-skill content.
  - Do NOT edit locked bullets (Rule 4): all 3 Meta bullets, Blackcoffer Intern's first bullet, Renault "7 BI dashboards" bullet. Copy them unmodified.
  - Resume MUST remain exactly 1 page. No edits that risk page overflow.
</behavioral_constraints>
===END RULES===

Note on applying Step 3 in this pipeline: Section 1 (Keyword Gap Analysis) and Section 3 (Change
Log) of the `<output_format>` above are reported back as text. Section 2 (Updated LaTeX File) is
not just printed — write it directly to `raj_maharajwala_resume_temporary.tex`, replacing that
file's entire contents. The project selection and technical-skills-menu-line selection from Step 1
above happen as part of producing this same file — apply them together with the bullet-level rules
in one pass, not as a separate edit.

## Step 4 — Write, compile, verify, deliver
1. Write the complete tailored resume using only the ATS-selected document to `raj_maharajwala_resume_temporary.tex`
   in the posting's work dir. Never write
   to or modify the base file or another worker's temporary file.
2. Compile from that unique job directory:
   `pdflatex -interaction=nonstopmode raj_maharajwala_resume_temporary.tex`
3. Check the page count from the compiler's own output — no extra tooling needed (`pdfinfo` /
   `pdftotext` are not installed on this machine). The last lines of pdflatex's output include:
   `Output written on raj_maharajwala_resume_temporary.pdf (N pages, ...)`
   It must read exactly `(1 page,`. If it reads `(2 pages,`:
   - Trim further within Rule 1's word-limit ceiling (shorten a bullet, not truncate it mid-word).
   - If still 2 pages, drop back to fewer relevant projects (but never below what the role-family
     rule in Step 1 mandates as "always keep").
   - Never touch `\geometry`, font-size (`\fontsize`), spacing (`\vspace`, `\entryGap`,
     `\sectionGap`, `\titlespacing`), or margin macros to force a fit — that is a forbidden layout
     adjustment, not a content edit. Re-compile and re-check after every content change.
4. Once the log confirms exactly 1 page, copy the compiled PDF into `skills/job_apply_automation/resume_pdfs/` as
   `resume_raj_maharajwala_<company>_<role_title>.pdf`, using lowercase snake case for the company
   and concise role title. Omit team, department, and location qualifiers when the core title is
   clear: Amazon's "Data Engineer II, OpsTech Team, OTS Anchor Team" becomes
   `resume_raj_maharajwala_amazon_data_engineer_ii.pdf`. Do not
   include a run ID or date in the filename. If that filename already exists, do not overwrite it:
   use `_2.pdf`, then `_3.pdf`, and so on for another position with the same company and role title.
   Also copy the PDF into the job dir as the short name `Raj_Maharajwala_Resume.pdf`
   (some ATSs, e.g. Phenom/Mastercard, reject long filenames; the form operator uploads this copy).
   Report the byte size of the final PDF (`ls -l`) in the RESUME_READY line so the operator can verify the upload.
   Keep the per-job working
   directory and tailoring log linked to the chosen PDF path. Keep build
   artifacts in the job directory; clean up only artifacts belonging to this job.
5. Margin/layout sanity check — required whenever Rule 3 (Technical Skills) touched that section (the
   page-count check alone can't catch a broken line-wrap there), and optional otherwise (e.g. page
   nearly full per the log): render a thumbnail with macOS's built-in Quick Look tool (no
   poppler/install needed) and inspect it — `qlmanage -t -s 1000 -o <output_dir> <path_to_pdf>` —
   then view the generated PNG and confirm the Technical Skills section is still exactly 4 lines,
   row-paired per the Step 1 layout invariant.
