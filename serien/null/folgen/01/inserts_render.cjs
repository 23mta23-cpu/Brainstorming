// Rendert die Standbilder aus inserts.html (1080x1920). Aufruf: node inserts_render.cjs <basis-url> <zielordner>
const { chromium } = require('playwright');
(async () => {
  const [basis, ziel] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [art, stufe] of [['protokoll', 0], ['protokoll', 1], ['terminal', 0], ['terminal', 1], ['sperr', 0], ['sperr', 1], ['ident', 0], ['ident', 1]]) {
    await p.goto(`${basis}?art=${art}&stufe=${stufe}`, { waitUntil: 'load' }); await p.waitForFunction(() => window.READY);
    await p.screenshot({ path: `${ziel}/${art}_${stufe}.png` });
  }
  await b.close(); console.log('ok');
})();
