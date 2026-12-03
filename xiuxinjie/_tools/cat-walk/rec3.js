const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, recordVideo: { dir: 'vid/p2', size: { width: 390, height: 844 } } });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8766/xiuxinjie/?v=' + Date.now(), { waitUntil: 'load' }); await p.waitForTimeout(6000);
  const go = async (x, y, ms, shot) => { await p.evaluate(([x, y]) => { tTarget = { x, y }; }, [x, y]); await p.waitForTimeout(ms); if (shot) await p.screenshot({ path: 'ff/' + shot + '.png' }); };
  await go(560, 1120, 3400, "p1");
  await go(470, 1060, 2000, "p2");
  await go(300, 1010, 2600);
  await go(150, 1010, 2400, "p3");
  await go(120, 1140, 2600, "p4");
  await ctx.close(); await b.close();
})();
