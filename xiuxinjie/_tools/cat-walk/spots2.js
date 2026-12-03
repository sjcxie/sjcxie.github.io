const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const [w,h] of [[390,844],[375,667]]) {
  const p = await b.newPage({ viewport:{width:w,height:h} }); const errs=[]; p.on('pageerror', e=>errs.push(e.message));
  await p.goto('http://localhost:8766/xiuxinjie/?v='+Date.now(), { waitUntil: 'load' }); await p.waitForTimeout(6000);
  const spots = await p.evaluate(() => SPOTS);
  for (const id of Object.keys(spots)) for (const side of [-1, 1]) {
    const s = spots[id];
    await p.evaluate(([s, side]) => { tTarget = null; tVel.speed = 0; const st = findWalkable(s.x + side * 70, s.y + 10) || s; tPos.x = st.x; tPos.y = st.y; tTarget = { x: s.x, y: s.y }; }, [s, side]);
    await p.waitForTimeout(400);
    const vis = async () => p.evaluate(() => { const e = [els.sit, els.idle].concat(els.walk).find(e => e.style.opacity === '1'); const r=e.getBoundingClientRect(); return [r.x,r.y,r.width,r.height,e.id,tFacing]; });
    const clip = (r) => ({ x: Math.max(0,r[0]-20), y: Math.max(0,r[1]-20), width: Math.max(10,Math.min(w-Math.max(0,r[0]-20), r[2]+40)), height: Math.max(10,Math.min(h-Math.max(0,r[1]-20), r[3]+40)) });
    const r1 = await vis(); await p.screenshot({ path: `sp3/${w}_${id}_${side}_a.png`, clip: clip(r1) });
    await p.waitForTimeout(3200);
    const r2 = await vis(); await p.screenshot({ path: `sp3/${w}_${id}_${side}_b.png`, clip: clip(r2) });
    console.log(w, id, side, r1[4], r1[5], r2[4], r2[5]);
  }
  console.log('errs', errs); await p.close();
  }
  await b.close();
})();
