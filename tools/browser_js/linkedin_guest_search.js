// Bulk card list via LinkedIn's guest endpoint. Run on a linkedin.com tab.
// Returns "id|title|company|location" rows, deduped by company+title.
// __MODE__ = "saved:kw1;kw2" (those keywords with the company filter of the current results tab) or keywords separated by ";".
async page => await page.evaluate(async (mode) => {
  const seen = new Set(), out = [], cur = new URLSearchParams(location.search), queries = [];
  if (mode.startsWith('saved:')) for (const kw of mode.slice(6).split(';')) for (const tpr of ['r604800','r2592000']) {
    queries.push(new URLSearchParams({keywords:kw, f_C:cur.get('f_C'), geoId:'102713980', f_TPR:tpr}));
  } else for (const kw of mode.split(';')) for (const tpr of ['r86400','r604800','r2592000']) queries.push(new URLSearchParams({keywords:kw, geoId:'102713980', f_E:'2,3', f_TPR:tpr}));
  let errs = 0;
  for (const q of queries) for (let start=0; start<600; start+=10) {
    q.set('start', start);
    const r = await fetch('/jobs-guest/jobs/api/seeMoreJobPostings/search?' + q);
    if (!r.ok) { errs++; if (r.status===429 && errs<8) { await new Promise(z=>setTimeout(z,8000)); continue; } break; }
    // regex parse: DOMParser yields nothing on linkedin.com pages
    const cards = (await r.text()).split(/<li[\s>]/).slice(1);
    if (!cards.length) break;
    const txt = m => m ? m[1].replace(/<[^>]*>/g,'').replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/\s+/g,' ').trim() : '';
    for (const h of cards) {
      const id = (h.match(/jobPosting:(\d+)/)||[])[1];
      const t = txt(h.match(/<h3[^>]*>([\s\S]*?)<\/h3>/)), c = txt(h.match(/<h4[^>]*>([\s\S]*?)<\/h4>/));
      const l = txt(h.match(/job-search-card__location[^>]*>([\s\S]*?)<\/span>/));
      const k = (c+'|'+t).toLowerCase();
      if (!id || seen.has(k)) continue; seen.add(k); out.push([id,t,c,l].join('|'));
    }
    await new Promise(z=>setTimeout(z,400));
  }
  return 'errs=' + errs + '\n' + out.join('\n');
}, '__MODE__')
