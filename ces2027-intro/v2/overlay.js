// 2D layer drawn over the 3D frame: cloud white-outs, location captions, route HUD, letterbox, end title.
import { T, P, clamp, lerp, eOutCubic, eInOut, rng } from './world.js';

const W = 1920, H = 1080, CX = W / 2, CY = H / 2, BAR = 64;
const MONT = "'Mont','Pret',sans-serif", PRET = "'Pret','Mont',sans-serif";
const eOutExpo = u => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u));
const KM = 9670; // great-circle ICN → LAS

const CAPTIONS = [
  [0.3, 2.45, '인천국제공항', 'INCHEON INTERNATIONAL AIRPORT · KOREA'],
  [3.12, 4.3, '태평양 횡단', null],
  [4.8, 6.25, '모하비 사막', 'MOJAVE DESERT · NEVADA, USA'],
  [6.7, 8.25, '라스베이거스 스트립', 'LAS VEGAS STRIP'],
  [8.55, 9.75, 'CES 2027 전시장', 'LAS VEGAS CONVENTION CENTER'],
];

const off = document.createElement('canvas'); off.width = W; off.height = H; const OX = off.getContext('2d');
const grains = [11, 22, 33, 44].map(seed => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), id = g.createImageData(256, 256), r = rng(seed); for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); return c; });

function txt(X, str, x, y, o = {}) {
  const { family = MONT, size = 40, weight = 900, fill = '#f3f6ff', align = 'center', ls = 0, alpha = 1, shadow = 0 } = o;
  if (alpha <= 0) return;
  X.save(); X.font = `${weight} ${size}px ${family}`; X.letterSpacing = ls + 'px'; X.textAlign = align; X.textBaseline = 'middle'; X.globalAlpha *= alpha;
  if (shadow) { X.shadowColor = 'rgba(0,0,0,0.75)'; X.shadowBlur = shadow; X.shadowOffsetY = 2; }
  X.fillStyle = fill; X.fillText(str, x + (align === 'center' ? ls / 2 : align === 'right' ? ls : 0), y); X.restore();
}
function glow(X, x, y, r, rgb, a) { if (a <= 0) return; const g = X.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`); X.fillStyle = g; X.beginPath(); X.arc(x, y, r, 0, 7); X.fill(); }

function whiteouts(X, t) {
  const layers = [
    [Math.pow(P(t, 2.5, T.space), 1.6) * (t < T.space) + (1 - P(t, T.space, T.space + 0.3)) * (t >= T.space), '255,236,226'],
    [Math.pow(P(t, T.vegas - 0.22, T.vegas), 1.5) * (t < T.vegas) + (1 - P(t, T.vegas, T.vegas + 0.32)) * (t >= T.vegas), '255,214,186'],
    [Math.pow(P(t, T.hall - 0.2, T.hall - 0.02), 2) * (t < T.hall) + (1 - P(t, T.hall, T.hall + 0.4)) * (t >= T.hall), '236,246,255'],
  ];
  for (const [a, rgb] of layers) if (a > 0.003 && a <= 1) { X.fillStyle = `rgba(${rgb},${Math.min(1, a)})`; X.fillRect(0, 0, W, H); }
}
function captions(X, t) {
  for (const [a, b, ko, en] of CAPTIONS) {
    if (t < a || t > b + 0.25) continue;
    const u = eOutExpo(P(t, a, a + 0.35)), out = 1 - P(t, b, b + 0.25), x = 118 - (1 - u) * 60, y = H - BAR - 120;
    X.save(); X.globalAlpha = u * out;
    X.fillStyle = '#ff6b1a'; X.fillRect(x, y - 44, 7, 96 * u);
    txt(X, ko, x + 28, y - 14, { family: PRET, size: 58, align: 'left', ls: 2, shadow: 18 });
    const sub = en || `PACIFIC OCEAN · ${Math.round(KM * eInOut(P(t, 3.15, 4.4))).toLocaleString('en-US')} KM`;
    txt(X, sub, x + 30, y + 36, { size: 22, weight: 700, align: 'left', ls: 7, fill: '#8fe6ff', shadow: 12 });
    X.restore();
  }
}
function routeHud(X, t) {
  const a = P(t, 0.4, 0.8) * (1 - P(t, 9.6, 9.9)); if (a <= 0) return;
  const prog = t < T.space ? 0.06 * P(t, 0, T.space) : t < T.vegas ? 0.06 + 0.84 * eInOut(P(t, T.space, T.vegas)) : 0.9 + 0.1 * P(t, T.vegas, T.hall);
  const x0 = W - 470, x1 = W - 190, y = BAR + 62;
  X.save(); X.globalAlpha = a; X.shadowColor = 'rgba(0,0,0,0.7)'; X.shadowBlur = 10;
  X.fillStyle = 'rgba(255,255,255,0.35)'; X.fillRect(x0, y - 1, x1 - x0, 2);
  X.fillStyle = '#ff6b1a'; X.fillRect(x0, y - 1.5, (x1 - x0) * prog, 3);
  for (const x of [x0, x1]) { X.fillStyle = '#fff'; X.beginPath(); X.arc(x, y, 4, 0, 7); X.fill(); }
  X.restore();
  glow(X, x0 + (x1 - x0) * prog, y, 16, '255,150,70', 0.9 * a); glow(X, x0 + (x1 - x0) * prog, y, 5, '255,255,255', a);
  txt(X, 'ICN', x0 - 18, y, { size: 22, weight: 900, align: 'right', ls: 3, alpha: a, shadow: 10 });
  txt(X, 'LAS', x1 + 18, y, { size: 22, weight: 900, align: 'left', ls: 3, alpha: a, shadow: 10 });
}
function title(X, t) {
  const dt = t - (T.hall + 0.08); if (dt < 0) return;
  // dark plate so the type reads over the hall
  const pa = P(dt, 0, 0.5); X.save(); X.translate(CX, CY - 10); X.scale(1.9, 1); glow(X, 0, 0, 520, '2,4,12', 0.9 * pa); X.restore();
  const yT = CY - 100, size = 250;
  OX.clearRect(0, 0, W, H); OX.font = `900 ${size}px ${MONT}`; OX.letterSpacing = '6px'; OX.textBaseline = 'middle'; OX.textAlign = 'left';
  const chars = [...'CES 2027'], widths = chars.map(c => OX.measureText(c).width), total = widths.reduce((a, b) => a + b, 0);
  const silver = OX.createLinearGradient(0, -110, 0, 110); silver.addColorStop(0, '#ffffff'); silver.addColorStop(0.5, '#eef3ff'); silver.addColorStop(1, '#8fa0c0');
  const molten = OX.createLinearGradient(0, -110, 0, 110); molten.addColorStop(0, '#ffe08a'); molten.addColorStop(0.5, '#ff6b1a'); molten.addColorStop(1, '#cf2f08');
  let x = CX - total / 2;
  chars.forEach((c, n) => { const u = eOutExpo(P(dt, n * 0.04, 0.5 + n * 0.04)), s = 1 + (1 - u) * 1.6; OX.save(); OX.globalAlpha = P(dt, n * 0.04, n * 0.04 + 0.12); OX.translate(x + widths[n] / 2, yT); OX.scale(s, s); OX.fillStyle = n > 3 ? molten : silver; OX.fillText(c, -widths[n] / 2, 0); OX.restore(); x += widths[n]; });
  const sw = P(dt, 0.75, 1.45);
  if (sw > 0 && sw < 1) { OX.save(); OX.globalCompositeOperation = 'source-atop'; const sx = lerp(-500, W + 500, eInOut(sw)), sg = OX.createLinearGradient(sx - 220, 0, sx + 220, 0); sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(0.5, 'rgba(255,255,255,0.95)'); sg.addColorStop(1, 'rgba(255,255,255,0)'); OX.transform(1, 0, -0.35, 1, 0, 0); OX.fillStyle = sg; OX.fillRect(-600, 0, W + 1800, H); OX.restore(); }
  X.save(); X.globalCompositeOperation = 'lighter'; X.filter = 'blur(26px)'; X.globalAlpha = 0.28; X.drawImage(off, 0, 0); X.restore();
  X.save(); X.shadowColor = 'rgba(0,0,0,0.6)'; X.shadowBlur = 30; X.drawImage(off, 0, 0); X.restore();

  const la = P(dt, 0.3, 0.7);
  txt(X, 'TECH INSIGHT REPORT', CX, CY - 300, { size: 26, weight: 700, ls: lerp(46, 16, eOutExpo(la)), alpha: la, fill: '#2fe0ff', shadow: 14 });
  const rw = eOutExpo(P(dt, 0.25, 0.85)) * 520, ry = CY + 66, rg = X.createLinearGradient(CX - rw, 0, CX + rw, 0);
  rg.addColorStop(0, 'rgba(255,107,26,0)'); rg.addColorStop(0.25, '#ff6b1a'); rg.addColorStop(0.75, '#2fe0ff'); rg.addColorStop(1, 'rgba(47,224,255,0)');
  X.fillStyle = rg; X.fillRect(CX - rw, ry - 2, rw * 2, 4);
  const ka = P(dt, 0.45, 0.85), ku = eOutExpo(ka);
  txt(X, '참관 결과 보고', CX, CY + 170 + (1 - ku) * 36, { family: PRET, size: 92, ls: lerp(60, 14, ku), alpha: ka, shadow: 24 });
  const ta = P(dt, 0.75, 1.15);
  txt(X, '기술의 최전선에서, 우리의 내일을 읽다', CX, CY + 262 + (1 - eOutExpo(ta)) * 18, { family: PRET, weight: 500, size: 36, ls: 6, alpha: ta, fill: '#c6d2ea', shadow: 16 });
  const ha = P(dt, 1.0, 1.4);
  txt(X, 'LAS VEGAS, NV', 110, H - BAR - 44, { size: 20, weight: 700, ls: 8, align: 'left', alpha: ha * 0.85, fill: '#9fb0cc' });
  txt(X, 'JANUARY 2027', W - 110, H - BAR - 44, { size: 20, weight: 700, ls: 8, align: 'right', alpha: ha * 0.85, fill: '#9fb0cc' });
}

export function drawOverlay(X, t) {
  const frame = Math.round(t * 60);
  whiteouts(X, t);
  // vignette
  const v = X.createRadialGradient(CX, CY, H * 0.45, CX, CY, H * 1.1); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.62)'); X.fillStyle = v; X.fillRect(0, 0, W, H);
  captions(X, t); routeHud(X, t); title(X, t);
  // grain
  X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = 0.06; X.fillStyle = X.createPattern(grains[frame % 4], 'repeat'); X.fillRect(0, 0, W, H); X.restore();
  // letterbox + fades
  X.fillStyle = '#000'; X.fillRect(0, 0, W, BAR); X.fillRect(0, H - BAR, W, BAR);
  const fi = 1 - P(t, 0, 0.3); if (fi > 0) { X.fillStyle = `rgba(0,0,0,${fi})`; X.fillRect(0, 0, W, H); }
}
