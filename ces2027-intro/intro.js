/* CES 2027 참관 보고 — 10s intro motion graphic (deterministic: every frame is a pure function of t) */
(() => {
const cv = document.getElementById('c');
const X = cv.getContext('2d');
const W = 1920, H = 1080, CX = W / 2, CY = H / 2, DUR = 10;

// ---- timeline (seconds) — keep in sync with audio.py ----
const T = { impact: 1.3, kw: 3.2, kwd: 0.4, map: 5.6, implode: 7.6, final: 7.9 };
const COL = { bg: '#03050b', cyan: '#2fe0ff', orange: '#ff6b1a', amber: '#ffb629', white: '#f3f6ff', navy: '#050916', dim: '#9fb0cc' };
const MONT = "'Mont','Pret',sans-serif", PRET = "'Pret','Mont',sans-serif";

const KW = [
  ['AI', '인공지능'], ['ROBOTICS', '로보틱스'], ['MOBILITY', '모빌리티'],
  ['SMART FACTORY', '스마트 팩토리'], ['DIGITAL TWIN', '디지털 트윈'], ['SUSTAINABILITY', '지속가능성'],
];

// ---- math helpers ----
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const P = (t, a, b) => clamp((t - a) / (b - a));
const lerp = (a, b, u) => a + (b - a) * u;
const eOutExpo = u => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u));
const eInExpo = u => (u <= 0 ? 0 : Math.pow(2, 10 * u - 10));
const eInOut = u => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const eOutCubic = u => 1 - Math.pow(1 - u, 3);
const eOutBack = u => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };
function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---- drawing helpers ----
function glow(x, y, r, rgb, a, ctx = X) {
  if (a <= 0 || r <= 0) return;
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
}
function setFont(ctx, family, size, weight, ls = 0) { ctx.font = `${weight} ${size}px ${family}`; ctx.letterSpacing = ls + 'px'; }
function txt(str, x, y, o = {}) {
  const { family = MONT, size = 40, weight = 900, fill = COL.white, align = 'center', ls = 0, alpha = 1, stroke = null, lw = 2, ctx = X, base = 'middle' } = o;
  if (alpha <= 0) return;
  ctx.save();
  setFont(ctx, family, size, weight, ls);
  ctx.textAlign = align; ctx.textBaseline = base; ctx.globalAlpha *= alpha;
  const ox = align === 'center' ? ls / 2 : align === 'right' ? ls : 0;
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.strokeText(str, x + ox, y); }
  else { ctx.fillStyle = fill; ctx.fillText(str, x + ox, y); }
  ctx.restore();
}
function typed(str, t, t0, cps) { return str.slice(0, Math.max(0, Math.floor((t - t0) * cps))); }
function brackets(alpha, inset = 46, len = 34) {
  if (alpha <= 0) return;
  X.save(); X.globalAlpha = alpha; X.strokeStyle = 'rgba(180,215,255,0.55)'; X.lineWidth = 2;
  for (const [sx, sy] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) {
    const x = sx > 0 ? inset : W - inset, y = sy > 0 ? inset : H - inset;
    X.beginPath(); X.moveTo(x + sx * len, y); X.lineTo(x, y); X.lineTo(x, y + sy * len); X.stroke();
  }
  X.restore();
}

// ---- precomputed assets ----
const r1 = rng(7);
const stars = Array.from({ length: 1500 }, () => ({ a: r1() * Math.PI * 2, r0: 30 + Math.pow(r1(), 0.75) * 950, d: r1(), c: r1() }));
function mkSparks(seed, n) { const r = rng(seed); return Array.from({ length: n }, () => ({ a: r() * Math.PI * 2, v: 500 + Math.pow(r(), 1.6) * 2600, k: 2.2 + r() * 2.5, life: 0.5 + r() * 1.1, c: r(), w: 1 + r() * 2.5 })); }
const sparksA = mkSparks(21, 340), sparksB = mkSparks(99, 300);
const r3 = rng(314);
const bokeh = Array.from({ length: 70 }, () => ({ x: r3() * W, y: r3() * H, r: 6 + r3() * 46, vx: (r3() - 0.5) * 30, vy: -8 - r3() * 26, a: 0.04 + r3() * 0.12, c: r3() }));
const r4 = rng(5150);
const speedLines = Array.from({ length: 90 }, () => ({ y: r4() * H, x: r4(), len: 120 + r4() * 620, v: 2.5 + r4() * 5, a: 0.08 + r4() * 0.3, w: 1 + r4() * 3 }));
const globePts = (() => { const n = 1700, out = [], ga = Math.PI * (3 - Math.sqrt(5)); for (let i = 0; i < n; i++) { const y = 1 - (i / (n - 1)) * 2, r = Math.sqrt(1 - y * y), th = ga * i; out.push([Math.cos(th) * r, y, Math.sin(th) * r]); } return out; })();
const grains = [11, 22, 33, 44].map(seed => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), id = g.createImageData(256, 256), r = rng(seed); for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); return c; });
const tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; const TX = tmp.getContext('2d');
const off = document.createElement('canvas'); off.width = W; off.height = H; const OX = off.getContext('2d');

// ---- shared layers ----
function background(t) {
  X.fillStyle = COL.bg; X.fillRect(0, 0, W, H);
  const g = X.createRadialGradient(CX, CY * 0.9, 0, CX, CY, 1200);
  g.addColorStop(0, 'rgba(22,40,84,0.55)'); g.addColorStop(0.55, 'rgba(8,14,34,0.35)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  X.fillStyle = g; X.fillRect(0, 0, W, H);
}
function gridFloor(t, alpha, horizon = H * 0.63) {
  if (alpha <= 0) return;
  X.save(); X.globalCompositeOperation = 'lighter'; X.lineWidth = 1.5;
  const fade = X.createLinearGradient(0, horizon, 0, H);
  fade.addColorStop(0, 'rgba(47,224,255,0)'); fade.addColorStop(1, `rgba(47,224,255,${0.42 * alpha})`);
  X.strokeStyle = fade;
  X.beginPath();
  for (let i = -24; i <= 24; i++) { X.moveTo(CX + i * 26, horizon); X.lineTo(CX + i * 420, H); }
  const ph = (t * 0.9) % 1;
  for (let i = 0; i < 14; i++) { const z = i + 1 - ph; const y = horizon + (H - horizon) * 1.25 / z; if (y <= H) { X.moveTo(0, y); X.lineTo(W, y); } }
  X.stroke();
  const hg = X.createLinearGradient(0, 0, W, 0);
  hg.addColorStop(0, 'rgba(47,224,255,0)'); hg.addColorStop(0.5, `rgba(120,235,255,${0.7 * alpha})`); hg.addColorStop(1, 'rgba(47,224,255,0)');
  X.fillStyle = hg; X.fillRect(0, horizon - 1, W, 2);
  X.restore();
}
function sparks(list, t, t0, cx, cy) {
  const dt = t - t0; if (dt < 0 || dt > 1.7) return;
  X.save(); X.globalCompositeOperation = 'lighter'; X.lineCap = 'round';
  for (const s of list) {
    if (dt > s.life) continue;
    const d = (s.v / s.k) * (1 - Math.exp(-s.k * dt)), d0 = (s.v / s.k) * (1 - Math.exp(-s.k * Math.max(0, dt - 0.035)));
    const a = Math.pow(1 - dt / s.life, 1.5), ca = Math.cos(s.a), sa = Math.sin(s.a);
    X.strokeStyle = s.c < 0.5 ? `rgba(255,150,60,${a})` : s.c < 0.85 ? `rgba(110,225,255,${a})` : `rgba(255,255,255,${a})`;
    X.lineWidth = s.w;
    X.beginPath(); X.moveTo(cx + ca * d0, cy + sa * d0 * 0.72); X.lineTo(cx + ca * d, cy + sa * d * 0.72); X.stroke();
  }
  X.restore();
}
function shockwave(t, t0, cx, cy, rgb = '160,230,255') {
  const dt = t - t0; if (dt < 0 || dt > 1.1) return;
  X.save(); X.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 2; i++) {
    const u = P(dt, i * 0.09, 0.95 + i * 0.09); if (u <= 0) continue;
    const r = eOutExpo(u) * (1500 - i * 300);
    X.strokeStyle = `rgba(${rgb},${(1 - u) * (0.85 - i * 0.3)})`; X.lineWidth = 2 + (1 - u) * (26 - i * 12);
    X.beginPath(); X.ellipse(cx, cy, r, r * 0.72, 0, 0, Math.PI * 2); X.stroke();
  }
  X.restore();
}

// ---- scene 1: warp (0 → impact) ----
function sceneWarp(t) {
  if (t > T.impact + 0.05) return;
  const u = P(t, 0, T.impact);
  const g = v => 3.3 * Math.pow(v, 2.2) + 0.22 * v;
  X.save(); X.globalCompositeOperation = 'lighter'; X.lineCap = 'round';
  const aIn = P(t, 0, 0.35);
  for (const s of stars) {
    const k = 1 + s.d * 1.3;
    const d1 = s.r0 * Math.exp(g(u) * k), d0 = s.r0 * Math.exp(g(Math.max(0, u - 0.05)) * k) - 1.5;
    if (d0 > 1250) continue;
    const ca = Math.cos(s.a), sa = Math.sin(s.a), a = aIn * (0.3 + 0.7 * s.d);
    X.strokeStyle = s.c < 0.68 ? `rgba(150,228,255,${a})` : s.c < 0.9 ? `rgba(255,255,255,${a})` : `rgba(255,150,70,${a})`;
    X.lineWidth = 0.8 + s.d * 2.2 * (0.5 + u);
    X.beginPath(); X.moveTo(CX + ca * d0, CY + sa * d0); X.lineTo(CX + ca * d1, CY + sa * d1); X.stroke();
  }
  const e = eInExpo(u);
  glow(CX, CY, 90 + e * 900, '110,215,255', 0.18 + 0.8 * e);
  glow(CX, CY, 30 + e * 260, '255,255,255', 0.35 + 0.65 * e);
  // horizon flare
  const lw = eOutExpo(P(t, 0.1, 0.8)) * W * 0.9;
  const lg = X.createLinearGradient(CX - lw / 2, 0, CX + lw / 2, 0);
  lg.addColorStop(0, 'rgba(47,224,255,0)'); lg.addColorStop(0.5, `rgba(200,245,255,${0.9 * aIn})`); lg.addColorStop(1, 'rgba(47,224,255,0)');
  X.fillStyle = lg; X.fillRect(CX - lw / 2, CY - 1.5 - e * 4, lw, 3 + e * 8);
  X.restore();
  // caption
  const ca = P(t, 0.2, 0.4) * (1 - P(t, 1.0, 1.2));
  const ls = lerp(10, 34, eOutCubic(P(t, 0.2, 1.2)));
  txt(typed('JANUARY 2027', t, 0.2, 40), CX, CY - 92, { size: 34, weight: 700, ls, alpha: ca, fill: '#d9f4ff' });
  txt(typed('LAS VEGAS · NEVADA', t, 0.42, 44), CX, CY + 92, { size: 24, weight: 700, ls: ls * 0.8, alpha: ca * 0.85, fill: COL.cyan });
}

// ---- scene 2: CES 2027 impact ----
function sceneImpact(t) {
  if (t < T.impact || t > T.kw + 0.02) return;
  const dt = t - T.impact;
  gridFloor(t, P(t, T.impact + 0.1, T.impact + 0.6) * (1 - P(t, 2.95, 3.15)));
  shockwave(t, T.impact, CX, CY);
  sparks(sparksA, t, T.impact, CX, CY);

  const out = eInExpo(P(t, 2.92, T.kw));
  X.save();
  X.translate(CX, CY); X.scale(1 + out * 9, 1 + out * 9); X.translate(-CX, -CY);
  X.globalAlpha = 1 - P(t, 3.02, T.kw);

  // CES
  const sIn = 1 + 3.2 * (1 - eOutExpo(P(dt, 0, 0.42)));
  const yC = CY - 105;
  const glitch = (t > 2.5 && t < 2.6) ? 22 : 0;
  const dx = 34 * Math.exp(-dt * 5.5) + glitch + 3;
  X.save(); X.translate(CX, yC); X.scale(sIn, sIn); X.translate(-CX, -yC);
  glow(CX, yC, 620, '60,150,255', 0.22 * P(dt, 0, 0.3));
  X.save(); X.globalCompositeOperation = 'lighter';
  const aC = P(dt, 0, 0.08);
  txt('CES', CX - dx, yC, { size: 400, ls: 24, fill: '#00d0ff', alpha: aC * 0.9 });
  txt('CES', CX + dx, yC, { size: 400, ls: 24, fill: '#ff5a10', alpha: aC * 0.9 });
  X.restore();
  const mg = X.createLinearGradient(0, yC - 170, 0, yC + 170);
  mg.addColorStop(0, '#ffffff'); mg.addColorStop(0.55, '#e7eefc'); mg.addColorStop(1, '#93a4c4');
  txt('CES', CX, yC, { size: 400, ls: 24, fill: mg, alpha: aC });
  X.restore();

  // 2027 slot-roll
  const yD = CY + 205, size = 190, slotH = size * 1.02;
  setFont(X, MONT, size, 900, 0);
  const slotW = X.measureText('0').width + 36;
  const digits = [2, 0, 2, 7], x0 = CX - slotW * 1.5;
  const og = X.createLinearGradient(0, yD - 90, 0, yD + 90);
  og.addColorStop(0, '#ffd66b'); og.addColorStop(0.5, COL.orange); og.addColorStop(1, '#d6340a');
  const aD = P(dt, 0.12, 0.3);
  if (aD > 0) {
    X.save(); X.beginPath(); X.rect(0, yD - slotH * 0.56, W, slotH * 1.12); X.clip();
    digits.forEach((d, i) => {
      const p = P(dt, 0.12, 0.62 + i * 0.16);
      const v = d + (14 + i * 6) * (1 - eOutBack(p));
      const speed = Math.abs((14 + i * 6) * (eOutBack(Math.min(1, p + 0.02)) - eOutBack(p)));
      const k = Math.floor(v);
      for (let n = k - 1; n <= k + 1; n++) {
        const y = yD + (n - v) * slotH, ch = String(((n % 10) + 10) % 10);
        if (speed > 0.25) { txt(ch, x0 + i * slotW, y - speed * 40, { size, fill: og, alpha: aD * 0.3 }); txt(ch, x0 + i * slotW, y + speed * 40, { size, fill: og, alpha: aD * 0.3 }); }
        txt(ch, x0 + i * slotW, y, { size, fill: og, alpha: aD });
      }
    });
    X.restore();
  }
  // tagline + rule
  const tl = P(t, 1.95, 2.35);
  txt('THE FUTURE, UNVEILED', CX, CY - 372, { size: 28, weight: 700, ls: lerp(40, 18, eOutExpo(tl)), alpha: tl, fill: COL.cyan });
  const rw = eOutExpo(P(t, 1.75, 2.3)) * 560;
  X.fillStyle = 'rgba(190,225,255,0.75)'; X.fillRect(CX - rw, CY + 78, rw * 2, 2);
  X.restore();
}

// ---- scene 3: keyword barrage ----
function sceneKeywords(t) {
  const i = Math.floor((t - T.kw) / T.kwd);
  if (t < T.kw || i > 5) return;
  const lt = t - T.kw - i * T.kwd, dir = i % 2 ? -1 : 1;
  const accent = i % 2 ? COL.orange : COL.cyan, rgb = i % 2 ? '255,107,26' : '47,224,255';
  const [word, ko] = KW[i];

  // speed lines
  X.save(); X.globalCompositeOperation = 'lighter';
  for (const s of speedLines) {
    const x = (((s.x + (t - T.kw) * s.v * 0.9 * dir) % 1) + 1) % 1 * (W + s.len * 2) - s.len;
    X.fillStyle = `rgba(${rgb},${s.a})`; X.fillRect(x, s.y, s.len, s.w);
  }
  X.restore();
  // giant ghost index
  txt(String(i + 1).padStart(2, '0'), CX + dir * (520 - lt * 300), CY, { size: 900, stroke: `rgba(${rgb},0.16)`, lw: 3 });

  const bIn = eOutExpo(P(lt, 0, 0.13)), bOut = eInExpo(P(lt, 0.31, 0.4));
  const bx = -dir * (1 - bIn) * W * 1.4 + dir * bOut * W * 1.4;
  const bandH = 430, sk = Math.tan(-13 * Math.PI / 180);
  X.save(); X.translate(CX + bx, CY); X.transform(1, 0, sk, 1, 0, 0);
  // band
  X.fillStyle = accent; X.fillRect(-W * 0.72, -bandH / 2, W * 1.44, bandH);
  X.fillStyle = 'rgba(255,255,255,0.9)'; X.fillRect(-W * 0.72, -bandH / 2 - 18, W * 1.44, 6); X.fillRect(-W * 0.72, bandH / 2 + 12, W * 1.44, 6);
  X.restore();

  // text
  setFont(X, MONT, 100, 900, 0);
  const size = Math.min(330, (1560 / X.measureText(word).width) * 100);
  const tIn = eOutExpo(P(lt, 0.02, 0.17));
  const tx = CX + dir * (1 - tIn) * 700 - dir * lt * 90 + dir * bOut * W * 1.2;
  const ty = CY - 34;
  X.save(); X.translate(tx, ty); X.transform(1, 0, sk * (1 + (1 - tIn) * 2), 1, 0, 0);
  for (let e = 2; e >= 1; e--) { // echo outlines
    X.save(); X.scale(1 + e * 0.16 * (1.2 - tIn * 0.6), 1 + e * 0.16 * (1.2 - tIn * 0.6));
    txt(word, dir * e * 26 * (1 - tIn), 0, { size, stroke: `rgba(5,9,22,${0.3 / e})`, lw: 3 });
    X.restore();
  }
  txt(word, 0, 0, { size, fill: COL.navy, alpha: P(lt, 0.02, 0.06) });
  txt(ko, 0, size * 0.37 + 66, { family: PRET, weight: 700, size: 54, ls: lerp(60, 22, eOutExpo(P(lt, 0.05, 0.25))), fill: COL.navy, alpha: P(lt, 0.06, 0.14) });
  X.restore();

  // HUD
  txt('KEY TRENDS', 110, 112, { size: 24, weight: 700, ls: 12, align: 'left', fill: COL.dim });
  txt(`${String(i + 1).padStart(2, '0')} / 06`, W - 110, 112, { size: 24, weight: 700, ls: 8, align: 'right', fill: accent });
  for (let n = 0; n < 6; n++) {
    X.fillStyle = n < i ? 'rgba(200,220,255,0.75)' : n === i ? accent : 'rgba(200,220,255,0.18)';
    const w = n === i ? 150 * P(lt, 0, 0.36) : 150;
    X.fillRect(CX - 480 + n * 162, H - 108, n === i ? w : 150, 5);
    if (n === i) { X.fillStyle = 'rgba(200,220,255,0.18)'; X.fillRect(CX - 480 + n * 162 + w, H - 108, 150 - w, 5); }
  }
}

// ---- scene 4: Seoul → Las Vegas ----
const D2R = Math.PI / 180;
function ll(lat, lon) { return [Math.cos(lat * D2R) * Math.sin(lon * D2R), Math.sin(lat * D2R), Math.cos(lat * D2R) * Math.cos(lon * D2R)]; }
const SEOUL = ll(37.57, 126.98), VEGAS = ll(36.17, -115.14);
function rot(v, lon0, tilt) {
  const a = -lon0 * D2R, x = v[0] * Math.cos(a) + v[2] * Math.sin(a), z = -v[0] * Math.sin(a) + v[2] * Math.cos(a);
  const b = tilt * D2R; return [x, v[1] * Math.cos(b) - z * Math.sin(b), v[1] * Math.sin(b) + z * Math.cos(b)];
}
function slerp(a, b, u) {
  const d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2], om = Math.acos(clamp(d, -1, 1)), so = Math.sin(om);
  const ka = Math.sin((1 - u) * om) / so, kb = Math.sin(u * om) / so;
  return [a[0] * ka + b[0] * kb, a[1] * ka + b[1] * kb, a[2] * ka + b[2] * kb];
}
function person(x, y, s, col) {
  X.save(); X.translate(x, y); X.scale(s, s);
  X.strokeStyle = col; X.lineWidth = 3; X.beginPath(); X.arc(0, 0, 38, 0, Math.PI * 2); X.stroke();
  X.fillStyle = col; X.beginPath(); X.arc(0, -9, 10, 0, Math.PI * 2); X.fill();
  X.beginPath(); X.arc(0, 26, 19, Math.PI, 0); X.closePath(); X.fill();
  X.restore();
}
function sceneRoute(t) {
  if (t < T.map || t > T.final) return;
  const imp = eInExpo(P(t, T.implode, T.final));
  X.save();
  X.translate(CX, CY); X.scale(1 - imp * 0.92, 1 - imp * 0.92); X.rotate(imp * 0.5); X.translate(-CX, -CY);
  X.globalAlpha = (1 - P(t, T.implode + 0.12, T.final)) * P(t, T.map, T.map + 0.12);

  // globe
  const gIn = eOutExpo(P(t, T.map, T.map + 0.55));
  const gx = 1330, gy = 548, R = 395 * lerp(0.72, 1, gIn);
  const lon0 = 168 + 30 * P(t, T.map, T.final), tilt = 30;
  X.save(); X.globalCompositeOperation = 'lighter';
  glow(gx, gy, R * 1.45, '40,120,255', 0.28 * gIn);
  const rim = X.createRadialGradient(gx, gy, R * 0.86, gx, gy, R * 1.04);
  rim.addColorStop(0, 'rgba(47,224,255,0)'); rim.addColorStop(0.85, `rgba(90,220,255,${0.4 * gIn})`); rim.addColorStop(1, 'rgba(47,224,255,0)');
  X.fillStyle = rim; X.beginPath(); X.arc(gx, gy, R * 1.04, 0, Math.PI * 2); X.fill();
  for (const p of globePts) {
    const q = rot(p, lon0, tilt); if (q[2] < 0) continue;
    X.fillStyle = `rgba(120,215,255,${(0.12 + 0.6 * q[2]) * gIn})`;
    const s = 1.4 + q[2] * 2.2; X.fillRect(gx + q[0] * R - s / 2, gy - q[1] * R - s / 2, s, s);
  }
  // arc
  const ap = eInOut(P(t, 5.95, 6.9)), N = 110, pts = [];
  for (let n = 0; n <= Math.round(N * ap); n++) {
    const u = n / N, v = slerp(SEOUL, VEGAS, u), h = 1 + 0.2 * Math.sin(Math.PI * u), q = rot(v, lon0, tilt);
    pts.push([gx + q[0] * R * h, gy - q[1] * R * h]);
  }
  if (pts.length > 1) {
    const ag = X.createLinearGradient(pts[0][0], 0, gx + R, 0); ag.addColorStop(0, COL.orange); ag.addColorStop(1, '#ffe08a');
    for (const [lw, a] of [[16, 0.16], [7, 0.4], [3, 1]]) {
      X.globalAlpha = a; X.strokeStyle = ag; X.lineWidth = lw; X.lineCap = 'round'; X.lineJoin = 'round';
      X.beginPath(); pts.forEach((p, n) => (n ? X.lineTo(p[0], p[1]) : X.moveTo(p[0], p[1]))); X.stroke();
    }
    X.globalAlpha = 1;
    const hd = pts[pts.length - 1];
    if (ap < 1) { glow(hd[0], hd[1], 60, '255,200,120', 0.9); glow(hd[0], hd[1], 14, '255,255,255', 1); }
  }
  // markers
  const mark = (v, t0, name, coord, side) => {
    const q = rot(v, lon0, tilt), x = gx + q[0] * R, y = gy - q[1] * R, a = P(t, t0, t0 + 0.1);
    if (a <= 0) return;
    for (let k = 0; k < 2; k++) { const u = ((t - t0) * 1.3 + k * 0.5) % 1; X.strokeStyle = `rgba(255,190,110,${(1 - u) * 0.8 * a})`; X.lineWidth = 2; X.beginPath(); X.arc(x, y, 8 + u * 46, 0, Math.PI * 2); X.stroke(); }
    glow(x, y, 26, '255,170,80', 0.9 * a); glow(x, y, 7, '255,255,255', a);
    const lx = x + side * 26, ly = y - 78;
    X.strokeStyle = `rgba(220,235,255,${0.7 * a})`; X.lineWidth = 1.5; X.beginPath(); X.moveTo(x, y); X.lineTo(lx, ly + 20); X.stroke();
    txt(typed(name, t, t0, 40), lx, ly - 14, { size: 30, weight: 900, ls: 4, align: side > 0 ? 'left' : 'right', alpha: a });
    txt(typed(coord, t, t0 + 0.06, 110), lx, ly + 16, { size: 17, weight: 700, ls: 3, align: side > 0 ? 'left' : 'right', alpha: a * 0.8, fill: COL.cyan });
  };
  mark(SEOUL, 5.82, 'SEOUL', '37.57°N 126.98°E', -1);
  mark(VEGAS, 6.88, 'LAS VEGAS', '36.17°N 115.14°W', 1);
  X.restore();

  // left copy
  const LX = 130;
  const rise = (str, y, t0, o) => { // masked rise-in
    const u = eOutExpo(P(t, t0, t0 + 0.45)); if (u <= 0) return;
    X.save(); X.beginPath(); X.rect(0, y - o.size * 0.62, W * 0.52, o.size * 1.2); X.clip();
    txt(str, LX, y + (1 - u) * o.size * 1.1, { align: 'left', ...o }); X.restore();
  };
  txt('MISSION — FIELD TRIP', LX + 4, 300, { size: 24, weight: 700, ls: 12, align: 'left', fill: COL.cyan, alpha: P(t, 5.7, 5.95) });
  X.fillStyle = COL.orange; X.fillRect(LX + 4, 336, eOutExpo(P(t, 5.7, 6.2)) * 120, 5);
  rise('SEOUL', 425, 5.78, { size: 104, ls: 2 });
  rise('LAS VEGAS', 540, 5.94, { size: 104, ls: 2, fill: COL.orange });
  const ka = P(t, 6.4, 6.7);
  txt('참관단 4인, 혁신의 현장으로', LX + 2, 668 + (1 - eOutExpo(ka)) * 24, { family: PRET, weight: 700, size: 48, ls: 3, align: 'left', alpha: ka });
  for (let n = 0; n < 4; n++) {
    const u = P(t, 6.72 + n * 0.09, 6.98 + n * 0.09); if (u <= 0) continue;
    const x = LX + 42 + n * 112, y = 792;
    if (n) { X.strokeStyle = `rgba(160,200,255,${0.5 * u})`; X.lineWidth = 2; X.beginPath(); X.moveTo(x - 112 + 42, y); X.lineTo(x - 112 + 42 + (112 - 84) * u, y); X.stroke(); }
    X.save(); X.globalCompositeOperation = 'lighter'; glow(x, y, 70, n === 0 ? '255,140,60' : '47,224,255', 0.25 * u); X.restore();
    person(x, y, eOutBack(u), n === 0 ? COL.orange : COL.cyan);
  }
  txt('4 EXPLORERS · 1 MISSION', LX + 4, 882, { size: 22, weight: 700, ls: 9, align: 'left', fill: COL.dim, alpha: P(t, 7.05, 7.3) });
  X.restore();

  // implosion core
  if (imp > 0) { X.save(); X.globalCompositeOperation = 'lighter'; glow(CX, CY, 60 + imp * 520, '120,215,255', imp); glow(CX, CY, 20 + imp * 160, '255,255,255', imp); X.restore(); }
}

// ---- scene 5: title ----
function sceneFinal(t) {
  if (t < T.final) return;
  const dt = t - T.final, zoom = 1 + 0.03 * P(t, T.final, DUR);
  X.save(); X.translate(CX, CY); X.scale(zoom, zoom); X.translate(-CX, -CY);

  gridFloor(t * 0.5, 0.5 * P(dt, 0.2, 1.0), H * 0.8);
  X.save(); X.globalCompositeOperation = 'lighter';
  const bA = P(dt, 0.1, 0.9);
  for (const b of bokeh) {
    const x = (((b.x + b.vx * dt) % W) + W) % W, y = (((b.y + b.vy * dt) % H) + H) % H;
    glow(x, y, b.r, b.c < 0.6 ? '60,190,255' : '255,130,50', b.a * bA * (0.7 + 0.3 * Math.sin(dt * 2 + b.x)));
  }
  glow(CX, CY - 60, 900, '40,110,255', 0.2 * bA);
  X.restore();
  shockwave(t, T.final, CX, CY, '255,200,150');
  sparks(sparksB, t, T.final, CX, CY);

  // main title on offscreen (for light sweep + bloom)
  const yT = CY - 108, size = 250;
  OX.clearRect(0, 0, W, H);
  const chars = [...'CES 2027'];
  setFont(OX, MONT, size, 900, 6);
  const widths = chars.map(c => OX.measureText(c).width), total = widths.reduce((a, b) => a + b, 0);
  let x = CX - total / 2;
  const silver = OX.createLinearGradient(0, yT - 110, 0, yT + 110);
  silver.addColorStop(0, '#ffffff'); silver.addColorStop(0.5, '#eef3ff'); silver.addColorStop(1, '#8fa0c0');
  const molten = OX.createLinearGradient(0, yT - 110, 0, yT + 110);
  molten.addColorStop(0, '#ffe08a'); molten.addColorStop(0.5, COL.orange); molten.addColorStop(1, '#cf2f08');
  OX.save(); OX.beginPath(); OX.rect(0, yT - size * 0.6, W, size * 1.2); OX.clip();
  chars.forEach((c, n) => {
    const u = eOutExpo(P(dt, 0.04 + n * 0.045, 0.6 + n * 0.045));
    txt(c, x, yT + (1 - u) * size * 1.25, { ctx: OX, size, ls: 6, align: 'left', fill: n > 3 ? molten : silver });
    x += widths[n];
  });
  OX.restore();
  const sw = P(dt, 0.95, 1.75);
  if (sw > 0 && sw < 1) {
    OX.save(); OX.globalCompositeOperation = 'source-atop';
    const sx = lerp(-500, W + 500, eInOut(sw));
    const sg = OX.createLinearGradient(sx - 220, 0, sx + 220, 0);
    sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(0.5, 'rgba(255,255,255,0.95)'); sg.addColorStop(1, 'rgba(255,255,255,0)');
    OX.transform(1, 0, -0.35, 1, 0, 0); OX.fillStyle = sg; OX.fillRect(-600, 0, W + 1800, H);
    OX.restore();
  }
  X.save(); X.globalCompositeOperation = 'lighter'; X.filter = 'blur(28px)'; X.globalAlpha = 0.55; X.drawImage(off, 0, 0); X.restore();
  X.drawImage(off, 0, 0);

  // label, rule, Korean title, tagline
  const la = P(dt, 0.35, 0.8);
  txt('TECH INSIGHT REPORT', CX, CY - 318, { size: 26, weight: 700, ls: lerp(46, 16, eOutExpo(la)), alpha: la, fill: COL.cyan });
  const rw = eOutExpo(P(dt, 0.3, 0.95)) * 520, ry = CY + 62;
  const rg = X.createLinearGradient(CX - rw, 0, CX + rw, 0);
  rg.addColorStop(0, 'rgba(255,107,26,0)'); rg.addColorStop(0.25, COL.orange); rg.addColorStop(0.75, COL.cyan); rg.addColorStop(1, 'rgba(47,224,255,0)');
  X.fillStyle = rg; X.fillRect(CX - rw, ry - 2, rw * 2, 4);
  if (rw > 4) { X.save(); X.globalCompositeOperation = 'lighter'; glow(CX - rw * 0.75, ry, 26, '255,140,60', 0.8); glow(CX + rw * 0.75, ry, 26, '80,225,255', 0.8); X.restore(); }
  const ka = P(dt, 0.55, 1.0), ku = eOutExpo(ka);
  txt('참관 결과 보고', CX, CY + 168 + (1 - ku) * 40, { family: PRET, size: 92, ls: lerp(60, 14, ku), alpha: ka });
  const ta = P(dt, 0.9, 1.35);
  txt('기술의 최전선에서, 우리의 내일을 읽다', CX, CY + 262 + (1 - eOutExpo(ta)) * 20, { family: PRET, weight: 500, size: 36, ls: 6, alpha: ta, fill: '#b9c6de' });
  X.restore();

  const ha = P(dt, 1.15, 1.55);
  brackets(ha);
  txt('LAS VEGAS, NV', 100, H - 92, { size: 20, weight: 700, ls: 8, align: 'left', alpha: ha * 0.85, fill: COL.dim });
  txt('JANUARY 2027', W - 100, H - 92, { size: 20, weight: 700, ls: 8, align: 'right', alpha: ha * 0.85, fill: COL.dim });
}

// ---- post ----
const HITS = [[T.impact, 30], [T.final, 24], ...KW.map((_, i) => [T.kw + i * T.kwd, 9])];
function shake(t) { let x = 0, y = 0; for (const [h, A] of HITS) { const d = t - h; if (d < 0 || d > 0.7) continue; const e = A * Math.exp(-d * 9); x += e * Math.sin(d * 95 + h * 7); y += e * Math.cos(d * 83 + h * 3); } return [x, y]; }
const GLITCH = [[1.3, 1.42, 1], [2.5, 2.6, 0.7], [3.1, 3.22, 0.9], [5.54, 5.66, 0.8], [7.88, 7.98, 0.9]];
function glitch(t, frame) {
  const g = GLITCH.find(([a, b]) => t >= a && t < b); if (!g) return;
  const r = rng(1000 + frame * 13); TX.clearRect(0, 0, W, H); TX.drawImage(cv, 0, 0);
  const n = Math.round(4 + 8 * g[2]);
  for (let i = 0; i < n; i++) {
    const y = r() * H, h = 8 + r() * 90, dx = (r() - 0.5) * 260 * g[2];
    X.drawImage(tmp, 0, y, W, h, dx, y, W, h);
    if (r() < 0.3) { X.fillStyle = r() < 0.5 ? 'rgba(47,224,255,0.35)' : 'rgba(255,107,26,0.35)'; X.fillRect(r() * W, y, 200 + r() * 600, 3 + r() * 6); }
  }
}
function post(t, frame) {
  // flashes
  let f = Math.max(0, 1 - (t - T.impact) / 0.28) * (t >= T.impact) + Math.max(0, 1 - (t - T.final) / 0.32) * (t >= T.final);
  for (let i = 0; i < 6; i++) { const d = t - (T.kw + i * T.kwd); if (d >= 0 && d < 0.09) f += 0.3 * (1 - d / 0.09); }
  f += eInExpo(P(t, T.impact - 0.12, T.impact)) * (t < T.impact) * 0.9;
  if (f > 0) { X.fillStyle = `rgba(235,246,255,${Math.min(1, f)})`; X.fillRect(0, 0, W, H); }
  // vignette
  const v = X.createRadialGradient(CX, CY, H * 0.42, CX, CY, H * 1.08);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.72)');
  X.fillStyle = v; X.fillRect(0, 0, W, H);
  // grain
  X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = 0.07;
  X.fillStyle = X.createPattern(grains[frame % 4], 'repeat'); X.fillRect(0, 0, W, H); X.restore();
  // fade in from black
  const fi = 1 - P(t, 0, 0.25); if (fi > 0) { X.fillStyle = `rgba(0,0,0,${fi})`; X.fillRect(0, 0, W, H); }
}

function render(t) {
  t = clamp(t, 0, DUR);
  const frame = Math.round(t * 60);
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; X.filter = 'none';
  background(t);
  const [sx, sy] = shake(t);
  X.save(); X.translate(sx, sy);
  sceneWarp(t); sceneImpact(t); sceneKeywords(t); sceneRoute(t); sceneFinal(t);
  if (t >= T.impact + 0.5 && t < T.final) brackets(P(t, T.impact + 0.5, T.impact + 0.9) * (1 - P(t, T.implode, T.final)));
  X.restore();
  glitch(t, frame);
  post(t, frame);
}
window.renderFrame = render;
window.DUR = DUR;

document.fonts.ready.then(() => Promise.all([
  document.fonts.load("900 40px 'Mont'"), document.fonts.load("700 40px 'Mont'"),
  document.fonts.load("900 40px 'Pret'", '참'), document.fonts.load("700 40px 'Pret'", '참'), document.fonts.load("500 40px 'Pret'", '참'),
])).then(() => {
  window.READY = true;
  if (new URLSearchParams(location.search).has('render')) return;
  let t0 = null; const LOOP = DUR + 1.2;
  const tick = now => { if (t0 === null) t0 = now; render(Math.min(DUR, ((now - t0) / 1000) % LOOP)); requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
  addEventListener('click', () => { t0 = null; });
});
})();
