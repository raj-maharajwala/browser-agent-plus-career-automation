async page => page.evaluate(()=>{
  const out=[];
  document.querySelectorAll('input:not([type=hidden]),select,textarea,button[aria-haspopup=listbox]').forEach(e=>{
    if(!e.offsetParent) return;
    const l = e.closest('[data-automation-id^=formField]');
    const lab=(l?l.innerText:'').slice(0,90).replace(/\n+/g,' ');
    out.push((e.getAttribute('data-automation-id')||e.id||e.name)+'|'+e.tagName+'|'+e.type+'|'+(e.value||e.innerText||'').slice(0,40)+'|'+lab);
  });
  return out;})
