// Fetch JD text for comma-separated job ids via LinkedIn's guest endpoint. Returns JSON {id: {text, apply}}.
async page => await page.evaluate(async (ids) => {
  const out = {};
  for (const id of ids.split(',')) {
    let r = await fetch('/jobs-guest/jobs/api/jobPosting/' + id);
    if (r.status === 429) { await new Promise(z=>setTimeout(z,10000)); r = await fetch('/jobs-guest/jobs/api/jobPosting/' + id); }
    if (!r.ok) { out[id] = {err: r.status}; continue; }
    const h = await r.text();
    const m = h.match(/show-more-less-html__markup[^>]*>([\s\S]*?)<\/div>/);
    const a = h.match(/id="applyUrl"[^>]*><!--"([^"]*)"/);
    out[id] = {text: (m?m[1]:'').replace(/<[^>]*>/g,' ').replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/\s+/g,' ').trim(), apply: a?a[1].split('?')[0]:'', closed: /No longer accepting/.test(h)};
    await new Promise(z=>setTimeout(z,700));
  }
  return JSON.stringify(out);
}, '__IDS__')
