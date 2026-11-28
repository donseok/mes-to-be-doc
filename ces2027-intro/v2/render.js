// Frame renderer. Serves the project over http (ES modules need it) and captures frames deterministically.
//   node render.js <outDir> --fps 60 --from 0 --to 720        (frame index range, for parallel chunks)
//   node render.js <outDir> --times 0.5,3.2,7                 (stills)   [--scale 0.5] [--msaa 0]
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2), out = args[0] || 'frames';
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : args[i + 1]; };
const fps = Number(opt('fps', 60)), scale = opt('scale', '1'), msaa = opt('msaa', '4');
const times = opt('times', null) ? opt('times').split(',').map(Number) : null;
const ROOT = path.join(__dirname, '..');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.json': 'application/json' };

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const server = http.createServer((req, res) => {
    const f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
    if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text().slice(0, 400)); });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${server.address().port}/v2/index.html?render=1&scale=${scale}&msaa=${msaa}`);
  await page.waitForFunction('window.READY === true || window.FAILED', null, { timeout: 180000 });
  const failed = await page.evaluate('window.FAILED'); if (failed) { console.log('INIT FAILED', failed); process.exit(1); }
  const dur = await page.evaluate('window.DUR');
  const total = Math.round(dur * fps), from = Number(opt('from', 0)), to = Math.min(total, Number(opt('to', total)));
  const list = times ? times.map(t => [t, `t${t.toFixed(2).padStart(5, '0')}.jpg`]) : Array.from({ length: to - from }, (_, i) => [(from + i) / fps, `${String(from + i).padStart(4, '0')}.jpg`]);
  const t0 = Date.now();
  for (let i = 0; i < list.length; i++) {
    const b64 = await page.evaluate(t => { window.renderFrame(t); return document.getElementById('c').toDataURL('image/jpeg', 0.96).slice(23); }, list[i][0]);
    fs.writeFileSync(path.join(out, list[i][1]), Buffer.from(b64, 'base64'));
    if (i % 30 === 0) console.log(`${list[i][1]} (${i + 1}/${list.length}) ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  console.log(`done ${list.length} frames in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  await browser.close(); server.close();
})();
