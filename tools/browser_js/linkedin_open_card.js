// Usage: run-code "$(sed 's/__RE__/Siemens Healthineers.*Data Engineer/' tools/browser_js/linkedin_open_card.js)"
// Clicks the LinkedIn result card whose accessible name matches the regex (searches all frames), waits, returns JD text (first 4500 chars after "About the job") plus the right-pane header.
async page => {
  let clicked = false;
  for (const f of page.frames()) {
    const l = f.getByRole('button', { name: /__RE__/ }).first();
    if (await l.count()) { await l.click(); clicked = true; break; }
  }
  if (!clicked) return 'CARD NOT FOUND';
  await page.waitForTimeout(2500);
  return await page.evaluate(() => {
    const t = document.body.innerText; const i = t.indexOf('About the job');
    return t.slice(Math.max(0, i - 350), i - 200).replace(/\n+/g,' | ') + '\n=====\n' + t.slice(i, i + 4500);
  });
}
