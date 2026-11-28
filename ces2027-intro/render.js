// Renders index.html frame-by-frame to PNG (deterministic). Usage: node render.js <outDir> [fps] [onlyTimes,comma,separated]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const out = process.argv[2] || 'frames';
  const fps = Number(process.argv[3] || 60);
  const only = process.argv[4] ? process.argv[4].split(',').map(Number) : null;
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto('file://' + path.join(__dirname, 'index.html') + '?render=1');
  await page.waitForFunction('window.READY === true');
  const dur = await page.evaluate('window.DUR');
  const times = only || Array.from({ length: Math.round(dur * fps) }, (_, i) => i / fps);
  for (let i = 0; i < times.length; i++) {
    const b64 = await page.evaluate(t => { window.renderFrame(t); return document.getElementById('c').toDataURL('image/png').slice(22); }, times[i]);
    const name = only ? `t${times[i].toFixed(2)}.png` : `${String(i).padStart(4, '0')}.png`;
    fs.writeFileSync(path.join(out, name), Buffer.from(b64, 'base64'));
    if (i % 60 === 0) console.log(`frame ${i}/${times.length}`);
  }
  await browser.close();
})();
