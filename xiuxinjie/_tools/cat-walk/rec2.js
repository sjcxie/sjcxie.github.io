const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, recordVideo: { dir: 'vid/ff', size: { width: 390, height: 844 } } });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8766/xiuxinjie/?v=' + Date.now(), { waitUntil: 'load' }); await p.waitForTimeout(6000);
  await p.evaluate(() => { tTarget = { x: 230, y: 1180 }; }); await p.waitForTimeout(2200);
  await p.screenshot({ path: 'ff/shot-walk.png' });
  await p.evaluate(() => { tTarget = { x: 470, y: 1120 }; }); await p.waitForTimeout(3600);
  await p.screenshot({ path: 'ff/shot-stop.png' });
  await p.evaluate(() => { tTarget = { x: 330, y: 1000 }; }); await p.waitForTimeout(4500);
  await ctx.close(); await b.close();
})();
