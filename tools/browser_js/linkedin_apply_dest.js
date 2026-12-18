// Usage: run-code "$(sed 's/__RE__/Kraft Heinz.*Data Engineer II/' tools/browser_js/linkedin_apply_dest.js)"
// Opens the card, clicks Apply, returns the destination URL host+path (no query) of the new tab and leaves that tab open (close it with tab-close).
async page => {
  for (const f of page.frames()) {
    const l = f.getByRole('button', { name: /__RE__/ }).first();
    if (await l.count()) { await l.click(); break; }
  }
  await page.waitForTimeout(2500);
  let ap = null;
  for (const f of page.frames()) {
    const a = f.getByRole('link', { name: /^Apply|Apply on company/ }).first();
    const b = f.getByRole('button', { name: /^Apply/ }).first();
    if (await a.count()) { ap = a; break; }
    if (await b.count()) { ap = b; break; }
  }
  if (!ap) return 'NO APPLY BUTTON';
  const [np] = await Promise.all([page.context().waitForEvent('page', { timeout: 10000 }).catch(() => null), ap.click()]);
  if (!np) return 'NO NEW TAB (maybe Easy Apply)';
  await np.waitForLoadState('domcontentloaded').catch(() => {});
  await np.waitForTimeout(3000);
  const u = new URL(np.url());
  return u.host + u.pathname + ' | ' + (await np.title()).slice(0, 80);
}
