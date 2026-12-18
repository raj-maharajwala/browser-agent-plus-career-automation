# Referral reply automation: skill brain (skeleton, not built yet)

Purpose: find people and "learn job" posts, then send a referral request or cold reach.

## Planned flow (to design)
Orchestrator, lead-search worker, message-draft workers (no browser), one browser operator. Messages are reviewed by the user before sending until decided otherwise.

## Needs
`skills/playwright_browser_use.md`, `config/profile.local.yaml`, a lead tracker tool, `progress/referral_automation/`.

## Progress schemas (draft)
- `referral_lead.csv`: name,company,role,profile_url,source_post,status,found_at
- `referral_taken.csv`: name,company,job_title,job_url,message_sent_at,reply_status

## Decide later
Daily send cap, rate limits, message tone, approval step.
