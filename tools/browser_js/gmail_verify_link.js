// Follow an email-verification LINK without printing it. Usage:
//   playwright-cli -s=job-applications run-code "$(sed 's/__ACCT__/2/;s/__Q__/workday+bristol/' tools/browser_js/gmail_verify_link.js)"
// __ACCT__: Gmail /u/N index (see browser.gmail_accounts_note in config/profile.local.yaml)
// __Q__: Gmail search words joined by +, e.g. workday+bristol. Returns only the first 120 chars of the landing page.
async page => {
  const g = await page.context().newPage();
  await g.goto('https://mail.google.com/mail/u/__ACCT__/#search/__Q__', {waitUntil:'domcontentloaded'});
  await g.waitForTimeout(9000);
  if(!(await g.locator('tr.zA').count())){ await g.close(); return 'norows'; }
  await g.locator('tr.zA').first().click();
  await g.waitForTimeout(4000);
  const href = await g.evaluate(()=>{const a=[...document.querySelectorAll('div.a3s a')].find(a=>/verify|activate|myworkday/i.test(a.href+a.innerText)); return a?a.href:'';});
  if(!href){ await g.close(); return 'nolink'; }
  await g.goto(href, {waitUntil:'domcontentloaded'});
  await g.waitForTimeout(6000);
  const r = (await g.evaluate(()=>document.body.innerText)).slice(0,120).replace(/\n+/g,' / ');
  await g.close();
  return r;
}
