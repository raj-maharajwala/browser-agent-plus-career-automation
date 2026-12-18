async page => {
  const t = await page.evaluate(()=>document.body.innerText);
  const i = t.indexOf('About the job');
  const s = t.slice(i, i+9000);
  return {yrs:(s.match(/[^.\n]*(\d+\+?\s*(-|to)?\s*\d*\s*(years?|yrs)|[Bb]achelor|[Mm]aster|degree)[^.\n]*/g)||[]).slice(0,10), n:s.length};
}
