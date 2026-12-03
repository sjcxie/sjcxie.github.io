const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport:{width:390,height:844} });
  await p.goto('http://localhost:8766/xiuxinjie/?v='+Date.now(), { waitUntil: 'load' }); await p.waitForTimeout(6000);
  await p.evaluate(() => { tPos.x = 520; tPos.y = 1220; tTarget = { x: 140, y: 1220 }; window.__log = [];
    (function f(){ const i = els.walk.findIndex(e => e.style.opacity === '1'); __log.push([performance.now(), tPos.x, tPos.y, i, tFacing]); if (__log.length < 400) requestAnimationFrame(f); })(); });
  await p.waitForTimeout(6000);
  const log = await p.evaluate(() => __log);
  require('fs').writeFileSync('slide.json', JSON.stringify(log)); await b.close();
})();
