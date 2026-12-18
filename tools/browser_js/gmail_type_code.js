// Like gmail_enter_code.js but TYPES the digits with real key events (for OTP boxes that ignore fill()). Never prints the code.
//   playwright-cli -s=job-applications run-code "$(sed 's/__ACCT__/1/;s/__Q__/uber+newer_than:1h/;s/__LEN__/6/' tools/browser_js/gmail_type_code.js)"
// Uses the LAST code in the thread (Gmail groups resends in one conversation; the first one is stale).
// Returns 'typed N' or 'nocode'.
async page => {
  const g = await page.context().newPage();
  await g.goto('https://mail.google.com/mail/u/__ACCT__/#search/__Q__', {waitUntil:'domcontentloaded'});
  await g.waitForTimeout(9000);
  await g.locator('tr.zA').first().click();
  await g.waitForTimeout(4000);
  const t = await g.evaluate(()=>document.body.innerText);
  const all = [...t.matchAll(new RegExp('one-time pass code: (\\d{__LEN__})|\\b(\\d{__LEN__})\\b','g'))]; const last = all.length ? all[all.length-1] : null; const m = last ? [null, last[1]||last[2]] : null;
  await g.close();
  await page.bringToFront();
  if(!m) return 'nocode';
  const boxes = page.getByRole('textbox',{name:/verification code|code/i});
  await boxes.first().click();
  await page.keyboard.type(m[1], {delay:150});
  return 'typed '+m[1].length;
}
