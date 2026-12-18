# ATS login procedure

Read only when a login wall appears. No credential is ever written in this file.

0. **Email by mode (VERY IMPORTANT):** use the `apply_email` of the run: referral links -> `email_referral`, Google Doc / mass applying -> `email_mass_apply` (`get_config.py contact`). Pick the matching entry with `get_credential.py <site> --email <apply_email>`; create the account with that email when none exists (no need to ask). Same standard password for both.
1. Find the site: `.venv_claude/bin/python tools/get_credential.py list`, then `get_credential.py <site>` (shows email, not the password). `default` is the general-purpose login.
2. Fill the password without exposing it:
   `playwright-cli -s=job-applications fill <ref> "$(.venv_claude/bin/python tools/get_credential.py <site> --field password)" >/dev/null 2>&1`
   Never put a password in a `run-code` or `eval` snippet (the tool echoes it), and do not snapshot or grep a filled password field.
3. No account: create one with the applicant email (`get_config.py contact`). The password is always the standard one (the user's instruction, stored as the `default` site password): run `tools/set_credential.py <site> --email <email>`, which stores it for the site without printing it, then fill it as in step 2. Do not generate a random password unless the user asks.
4. Rejected password or reset email that never arrives: skip the posting. Do not guess passwords.
5. Do not reuse ATS credentials on LinkedIn.

## Email verification codes and links
Read the destination address the ATS shows (it must be the `apply_email`), switch Gmail to that exact account, and use only the newest message. Do not return message bodies, snippets or locators that contain the code; read and enter it in one action and report only success or failure. If that account is not signed in, skip the posting.

Ready-made snippets (print only success or failure, never the secret):
- Code: `playwright-cli -s=job-applications run-code "$(sed 's/__ACCT__/2/;s/__Q__/<sender word>/;s/__LEN__/6/' tools/browser_js/gmail_enter_code.js)"` (IBM uses 7 digits in 7 boxes).
- Link (Workday and similar): same with `tools/browser_js/gmail_verify_link.js`; `__Q__` is search words joined by `+`, e.g. `workday+bristol`.
- Gmail account index: see `browser.gmail_accounts_note` (`get_config.py browser`) for which `/u/N` is which address. Never read an account that is not one of the two apply emails.

## When login fails
- Rejected password: skip (step 4). Transport errors (`ERR_HTTP2_PROTOCOL_ERROR`, blank page): retry once after reload, then once more after `close` and reopen; three failures means skip and log it (IBM, 2026-12-15). A created-but-unusable account is fine to leave; it is already stored via `set_credential.py`.
- Do not snapshot the page after filling a password: save snapshots to a file and grep non-password refs only.
