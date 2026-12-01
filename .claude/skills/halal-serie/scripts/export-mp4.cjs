// Rendert eine Seite mit bang-motion-Vertrag (window.OPENER = {tl, DURATION, ready, seek})
// Bild für Bild zu MP4. Ersatz für bang-motion/scripts/export-frames.mjs:
// nutzt das vorinstallierte Playwright statt puppeteer, Standard 1080x1920, schreibt direkt nach ffmpeg.
//
// node export-mp4.cjs <datei.html[?params] | url> <out.mp4> [fps=30] [breite=1080] [hoehe=1920]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const { pathToFileURL } = require('url');

(async () => {
  const [src, out = 'out.mp4', fps = 30, W = 1080, H = 1920] = process.argv.slice(2);
  if (!src) throw new Error('Aufruf: node export-mp4.cjs <datei.html[?params]> <out.mp4> [fps] [breite] [hoehe]');
  const [file, query = ''] = src.split('?');
  const u = /^https?:/.test(src) ? new URL(src) : new URL(pathToFileURL(path.resolve(file)).href + (query ? '?' + query : ''));
  u.searchParams.set('clean', '1');                        // bang-motion: kein Autoplay beim Export

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1 });
  await page.goto(u.href, { waitUntil: 'load', timeout: 60000 });
  await page.waitForFunction(() => window.OPENER && window.OPENER.ready &&
    (!window.OPENER.clipsReady || window.OPENER.clipsReady()), null, { timeout: 120000 });
  // Rückgabewerte nie serialisieren lassen (GSAP-Timeline ist ein riesiger Objektgraph -> Playwright hängt)
  await page.evaluate(() => document.fonts.ready.then(() => true));
  await page.evaluate(() => { window.OPENER.tl.pause(0); });
  const dur = await page.evaluate(() => window.OPENER.DURATION);
  const n = Math.ceil(dur * fps);

  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((ok, fail) => ff.on('close', c => (c ? fail(new Error('ffmpeg exit ' + c)) : ok())));

  for (let i = 0; i < n; i++) {
    await page.evaluate(async (t) => {                     // Zeit setzen, zwei rAF abwarten (wie export-frames.mjs)
      const O = window.OPENER;
      if (O.seekFrame) await O.seekFrame(t); else if (O.seek) O.seek(t); else O.tl.time(t);
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    }, i / fps);
    const png = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await done;
  await browser.close();
  console.log(`${out}: ${n} Frames @ ${fps} fps (${dur}s, ${W}x${H})`);
})().catch(e => { console.error(e.message || e); process.exit(1); });
