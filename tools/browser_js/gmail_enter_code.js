// Read the newest emailed numeric code and type it into the page's code boxes WITHOUT printing it. Usage:
//   playwright-cli -s=job-applications run-code "$(sed 's/__ACCT__/2/;s/__Q__/ibm/;s/__LEN__/7/' tools/browser_js/gmail_enter_code.js)"
// __LEN__ = number of digits (IBM = 7, many others 6). Handles one box or one box per digit. Returns 'filled N' or 'nocode'.
async page => {
  const g = await page.context().newPage();
  await g.goto('https://mail.google.com/mail/u/__ACCT__/#search/__Q__', {waitUntil:'domcontentloaded'});
  await g.waitForTimeout(9000);
  await g.locator('tr.zA').first().click();
  await g.waitForTimeout(4000);
  const t = await g.evaluate(()=>document.body.innerText);
  const m = t.match(new RegExp('\\b(\\d{__LEN__})\\b'));
  await g.close();
  if(!m) return 'nocode';
  const boxes = page.getByRole('textbox',{name:/verification code|code/i});
  const n = await boxes.count();
  if(n===1) await boxes.first().fill(m[1]);
  else for (let i=0;i<n && i<m[1].length;i++) await boxes.nth(i).fill(m[1][i]);
  return 'filled '+n;
}
