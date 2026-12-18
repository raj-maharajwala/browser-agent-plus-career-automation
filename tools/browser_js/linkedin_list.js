async page => {
  return await page.evaluate(async ()=>{
    const all=[...document.querySelectorAll('div,ul')].filter(e=>e.scrollHeight>e.clientHeight+50&&e.innerText.includes('connections')).sort((a,b)=>a.innerText.length-b.innerText.length);
    const e=all[0]; if(!e) return 'none';
    for(let i=0;i<4;i++){e.scrollTop=e.scrollHeight; await new Promise(r=>setTimeout(r,1200));}
    return e.innerText.replace(/\n+/g,' / ').replace(/ \/ (Verified job|connections? work here|company alumni work here|school alumni work here)[^/]*/g,'').slice(0,5000);
  });
}
