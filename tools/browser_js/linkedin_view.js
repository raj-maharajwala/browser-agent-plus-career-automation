// For comma-separated job ids, open each /jobs/view page in a new tab; return JSON {id:{apply,easy,closed,jd}}.
// apply = external destination decoded from LinkedIn's safety/go link (empty for Easy Apply).
async page => {
  const out = {};
  for (const id of '__IDS__'.split(',').slice(0,10)) {
    const p = await page.context().newPage();
    try {
      await p.goto('https://www.linkedin.com/jobs/view/' + id + '/', {waitUntil:'domcontentloaded', timeout:30000});
      await p.waitForTimeout(3500);
      out[id] = await p.evaluate(() => {
        const a = [...document.querySelectorAll('a')].find(x => /^(Apply|Apply on company website)$/i.test((x.innerText||'').trim()) || /^Apply on/i.test(x.getAttribute('aria-label')||''));
        let apply = a ? a.href : '';
        try { const u = new URL(apply); if (u.searchParams.get('url')) apply = u.searchParams.get('url'); const v = new URL(apply); apply = v.host + v.pathname.slice(0,90); } catch(e) {}
        const t = document.body.innerText, i = t.indexOf('About the job');
        return {apply, easy: /Easy Apply/.test(t.slice(0,1500)), closed: /No longer accepting/.test(t), jd: t.slice(i, i+7000)};
      });
    } catch (e) { out[id] = {err: String(e).slice(0,80)}; }
    await p.close();
  }
  return JSON.stringify(out);
}
