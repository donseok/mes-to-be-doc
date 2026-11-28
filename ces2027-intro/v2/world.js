// 3D world for the CES 2027 fly-through: Incheon runway → Pacific → Mojave desert → Strip → CES hall.
// Every frame is a pure function of t (seconds) so frames can be rendered in any order / in parallel.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const T = { space: 3.0, vegas: 4.5, strip: 6.5, hall: 10.0, end: 12.0 };

// ---------- helpers ----------
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const P = (t, a, b) => clamp((t - a) / (b - a));
export const lerp = (a, b, u) => a + (b - a) * u;
export const smooth = u => u * u * (3 - 2 * u);
export const eOutCubic = u => 1 - Math.pow(1 - u, 3);
export const eInOut = u => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
export function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const hash2 = (x, y) => { const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return n - Math.floor(n); };
function vnoise(x, y) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf); return lerp(lerp(hash2(xi, yi), hash2(xi + 1, yi), u), lerp(hash2(xi, yi + 1), hash2(xi + 1, yi + 1), u), v); }
function fbm(x, y) { let a = 0.5, s = 0; for (let i = 0; i < 5; i++) { s += a * vnoise(x, y); x *= 2.03; y *= 2.03; a *= 0.5; } return s; }
const col = (hex, k = 1) => new THREE.Color(hex).multiplyScalar(k);
const lerpCol = (out, stops, u) => { // stops: [[u, Color], ...]
  let i = 0; while (i < stops.length - 2 && u > stops[i + 1][0]) i++;
  return out.copy(stops[i][1]).lerp(stops[i + 1][1], clamp((u - stops[i][0]) / (stops[i + 1][0] - stops[i][0])));
};
function canvasTex(w, h, draw, repeat = false) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
const glowTex = canvasTex(64, 64, (g) => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,0.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
const softTex = canvasTex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,0.9)'); r.addColorStop(0.5, 'rgba(255,255,255,0.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });

function points(list, size, depthTest = true) { // list: [x,y,z,r,g,b]
  const g = new THREE.BufferGeometry(), n = list.length, p = new Float32Array(n * 3), c = new Float32Array(n * 3);
  list.forEach((v, i) => { p.set(v.slice(0, 3), i * 3); c.set(v.slice(3, 6), i * 3); });
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size, map: glowTex, vertexColors: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest, transparent: true, fog: false }));
  m.frustumCulled = false; return m;
}
function makeSky() {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false,
    uniforms: { cTop: { value: new THREE.Color() }, cHor: { value: new THREE.Color() }, cBot: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3(0, 0.1, -1) }, sunCol: { value: new THREE.Color() }, starAmt: { value: 0 } },
    vertexShader: 'varying vec3 vDir; void main(){ vDir=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `varying vec3 vDir; uniform vec3 cTop,cHor,cBot,sunDir,sunCol; uniform float starAmt;
      float hash(vec3 p){ return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453); }
      void main(){ vec3 d=normalize(vDir); float h=d.y;
        vec3 c=mix(cHor,cTop,pow(clamp(h,0.,1.),0.42)); c=mix(c,cBot,smoothstep(0.0,-0.18,h));
        float s=max(dot(d,normalize(sunDir)),0.);
        c+=sunCol*(pow(s,900.)*6.0+pow(s,40.)*0.55+pow(s,6.)*0.22);
        vec3 g=floor(d*260.); float st=step(0.9972,hash(g))*hash(g+1.7);
        c+=vec3(st)*starAmt*2.2*smoothstep(0.02,0.35,h);
        gl_FragColor=vec4(c,1.0); }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(18000, 48, 24), mat); m.frustumCulled = false; m.renderOrder = -100; return m;
}
function makeWind(n = 110, seed = 5) {
  const r = rng(seed), base = Array.from({ length: n }, () => ({ a: r() * Math.PI * 2, rad: 5 + r() * 34, z: r() }));
  const g = new THREE.BufferGeometry(), p = new Float32Array(n * 6); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const mat = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.2, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  const m = new THREE.LineSegments(g, mat); m.frustumCulled = false;
  m.userData.update = (camera, dist, len, opacity) => {
    const L = 260;
    base.forEach((b, i) => { const z = -L + ((b.z * L + dist) % L + L) % L, x = Math.cos(b.a) * b.rad, y = Math.sin(b.a) * b.rad; p.set([x, y, z, x, y, z - len], i * 6); });
    g.attributes.position.needsUpdate = true; mat.opacity = opacity; m.visible = opacity > 0.002;
    m.position.copy(camera.position); m.quaternion.copy(camera.quaternion);
  };
  return m;
}
function hermite(keys, t) {
  const n = keys.length; t = clamp(t, keys[0][0], keys[n - 1][0]);
  let i = 0; while (i < n - 2 && t > keys[i + 1][0]) i++;
  const k0 = keys[Math.max(i - 1, 0)], k1 = keys[i], k2 = keys[i + 1], k3 = keys[Math.min(i + 2, n - 1)];
  const dt = k2[0] - k1[0], u = (t - k1[0]) / dt, u2 = u * u, u3 = u2 * u, out = [];
  for (let c = 1; c <= 3; c++) {
    const m1 = (k2[c] - k0[c]) / (k2[0] - k0[0]) * dt, m2 = (k3[c] - k1[c]) / (k3[0] - k1[0]) * dt;
    out.push((2 * u3 - 3 * u2 + 1) * k1[c] + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * k2[c] + (u3 - u2) * m2);
  }
  return out;
}
function setCam(camera, pos, target, roll, fov) {
  camera.position.copy(pos); camera.up.set(0, 1, 0); camera.lookAt(target); camera.rotateZ(roll);
  camera.fov = fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
}
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function windowTex(seed, palette) {
  return canvasTex(128, 256, (g) => {
    g.fillStyle = '#04050a'; g.fillRect(0, 0, 128, 256); const r = rng(seed);
    for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) { if (r() > 0.52) continue; g.globalAlpha = 0.25 + r() * 0.75; g.fillStyle = palette[Math.floor(r() * palette.length)]; g.fillRect(x * 16 + 3, y * 16 + 4, 10, 8); }
  }, true);
}
function textTex(lines, o = {}) { // lines: [{t, font, size, color, y}]
  const { w = 1024, h = 256, bg = null, border = null, bulbs = null } = o;
  return canvasTex(w, h, (g) => {
    if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
    if (border) { g.strokeStyle = border; g.lineWidth = h * 0.045; g.strokeRect(h * 0.05, h * 0.05, w - h * 0.1, h - h * 0.1); }
    if (bulbs) { g.fillStyle = bulbs; const n = Math.round(w / (h * 0.11)); for (let i = 0; i <= n; i++) { for (const y of [h * 0.05, h * 0.95]) { g.beginPath(); g.arc(h * 0.05 + (w - h * 0.1) * i / n, y, h * 0.028, 0, 7); g.fill(); } } }
    g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const l of lines) {
      g.font = `${l.weight || 900} ${l.size}px ${l.font || "'Mont','Pret',sans-serif"}`; g.letterSpacing = (l.ls || 0) + 'px';
      if (l.glow) { g.shadowColor = l.glow; g.shadowBlur = l.size * 0.25; } else g.shadowBlur = 0;
      g.fillStyle = l.color; g.fillText(l.t, w / 2 + (l.ls || 0) / 2, l.y * h);
    }
  });
}
function box(w, h, d, mat, x, y, z) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); return m; }
const basic = (c, k = 1, o = {}) => new THREE.MeshBasicMaterial({ color: col(c, k), ...o });
const additive = (c, k, opacity) => new THREE.MeshBasicMaterial({ color: col(c, k), transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide });

// ====================================================================
// SCENE 1 — Incheon International Airport, dawn take-off
// ====================================================================
export function buildICN() {
  const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0x34406a, 0.00021);
  const sky = makeSky(); scene.add(sky);
  const su = sky.material.uniforms;
  su.cTop.value.set(0x06163f); su.cHor.value.set(0xff8f55).multiplyScalar(0.8); su.cBot.value.set(0x1a2036); su.sunCol.value.set(0xffc38a); su.sunDir.value.set(0.12, 0.045, -1); su.starAmt.value = 0.5;
  scene.add(new THREE.HemisphereLight(0x7f9be0, 0x2a1c14, 1.3));
  const sun = new THREE.DirectionalLight(0xffb27a, 2.2); sun.position.set(200, 160, -1000); scene.add(sun);
  const r = rng(101);

  const ground = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000), basic(0x0a1016)); ground.rotation.x = -Math.PI / 2; scene.add(ground);
  // runway
  const rwTex = canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = '#23262e'; g.fillRect(0, 0, w, h); const q = rng(9);
    for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${q() < 0.5 ? '255,255,255' : '0,0,0'},${q() * 0.07})`; g.fillRect(q() * w, q() * h, 2, 2 + q() * 5); }
    g.fillStyle = 'rgba(0,0,0,0.3)'; g.fillRect(70, 0, 30, h); g.fillRect(156, 0, 30, h); // rubber
    g.fillStyle = '#aeb4bd'; g.fillRect(8, 0, 5, h); g.fillRect(w - 13, 0, 5, h); g.fillRect(w / 2 - 3, 0, 6, h * 0.5);
  }, true);
  rwTex.repeat.set(1, 4600 / 60);
  const rw = new THREE.Mesh(new THREE.PlaneGeometry(60, 4600), new THREE.MeshBasicMaterial({ map: rwTex, color: col(0xffffff, 1.5), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  rw.rotation.x = -Math.PI / 2; rw.position.set(0, 0.05, -2100); scene.add(rw);
  const decal = canvasTex(512, 2048, (g, w, h) => {
    g.fillStyle = '#8f96a2';
    for (let i = 0; i < 12; i++) { if (i === 5 || i === 6) continue; g.fillRect(34 + i * 37.5, h - 330, 22, 290); } // threshold keys (near end)
    g.save(); g.translate(w / 2, h - 560); g.font = "900 250px 'Mont',sans-serif"; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('R', 0, 0); g.fillText('33', 0, -240); g.restore();
    for (let k = 0; k < 3; k++) for (const sx of [-1, 1]) for (let j = 0; j < 3 - k; j++) g.fillRect(w / 2 + sx * (95 + j * 34) - 11, h - 1250 - k * 330, 22, 190);
  });
  const dm = new THREE.Mesh(new THREE.PlaneGeometry(60, 240), new THREE.MeshBasicMaterial({ map: decal, color: col(0xffffff, 0.75), transparent: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, depthWrite: false }));
  dm.rotation.x = -Math.PI / 2; dm.position.set(0, 0.1, -105); scene.add(dm);
  // taxiways / apron
  for (const x of [-122, 122]) { const tw = new THREE.Mesh(new THREE.PlaneGeometry(30, 4600), basic(0x111319, 1, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); tw.rotation.x = -Math.PI / 2; tw.position.set(x, 0.04, -2100); scene.add(tw); }
  const apron = new THREE.Mesh(new THREE.PlaneGeometry(330, 2400), basic(0x14161c, 1, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); apron.rotation.x = -Math.PI / 2; apron.position.set(300, 0.04, -1300); scene.add(apron);

  // lights
  const edge = [], centre = [], tdz = [], taxi = [], flood = [], far = [];
  for (let z = 200; z >= -4400; z -= 30) { const amber = z < -3800; for (const x of [-31, 31]) edge.push([x, 1.0, z, amber ? 2.6 : 2.4, amber ? 1.6 : 2.4, amber ? 0.3 : 2.0]); }
  for (let x = -30; x <= 30; x += 4) edge.push([x, 1.0, -4410, 3, 0.12, 0.08], [x, 1.0, 214, 0.15, 3, 0.4]);
  for (let z = 190; z >= -4400; z -= 15) centre.push([0, 0.4, z, 1.6, 1.6, 1.4]);
  for (let z = -40; z >= -900; z -= 30) for (const sx of [-1, 1]) for (let j = 0; j < 3; j++) tdz.push([sx * (9 + j * 1.6), 0.4, z, 1.6, 1.6, 1.4]);
  for (let z = 200; z >= -4400; z -= 30) for (const x of [-138, -106, 106, 138]) taxi.push([x, 0.8, z, 0.12, 0.4, 2.8]);
  for (let z = 190; z >= -4400; z -= 20) for (const x of [-122, 122]) taxi.push([x, 0.6, z, 0.15, 2.0, 0.4]);
  scene.add(points(edge, 4.2, false), points(centre, 1.7, false), points(tdz, 1.3, false), points(taxi, 2.4, false));

  // terminal
  const win = [windowTex(1, ['#cfe9ff', '#9fd0ff', '#ffe2b0', '#ffffff']), windowTex(2, ['#ffd9a0', '#fff2d0', '#9fd0ff'])];
  const term = new THREE.BoxGeometry(170, 36, 2000); { const uv = term.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 26, uv.getY(i) * 1); }
  const tm = new THREE.Mesh(term, new THREE.MeshBasicMaterial({ map: win[0], color: col(0xffffff, 1.1) })); tm.position.set(500, 18, -1300); scene.add(tm);
  const roofG = new THREE.CylinderGeometry(100, 100, 2040, 28, 1, false, Math.PI / 2, Math.PI); roofG.rotateX(Math.PI / 2);
  const roof = new THREE.Mesh(roofG, new THREE.MeshStandardMaterial({ color: 0x9fb2cc, roughness: 0.35, metalness: 0.5, side: THREE.DoubleSide })); roof.scale.y = 0.26; roof.position.set(500, 35, -1300); scene.add(roof);
  for (let i = 0; i < 9; i++) { // piers, jet bridges, flood lights
    const z = -420 - i * 215;
    scene.add(box(60, 9, 7, basic(0x7f93b0, 0.5), 385, 7, z)); flood.push([330, 32, z + 102, 3.0, 2.5, 1.8]);
    scene.add(box(1.2, 32, 1.2, basic(0x30343c), 330, 16, z + 102));
  }
  scene.add(points(flood, 9));
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(400, 100), new THREE.MeshBasicMaterial({
    map: textTex([{ t: '인천국제공항', font: "'Pret','Mont',sans-serif", size: 118, color: '#ffffff', y: 0.36, ls: 16 }, { t: 'INCHEON INTERNATIONAL AIRPORT', size: 44, color: '#8fe6ff', y: 0.76, ls: 9, weight: 700 }], { w: 1024, h: 256 }),
    transparent: true, color: col(0xffffff, 1.5), fog: false, depthWrite: false,
  }));
  sign.position.set(392, 98, -1250); sign.rotation.y = -0.95; scene.add(sign);

  // airliners at the gates
  const airliner = (() => {
    const white = [], blue = [];
    const f = new THREE.CapsuleGeometry(3.0, 36, 6, 14); f.rotateZ(Math.PI / 2); white.push(f);
    const wg = new THREE.BoxGeometry(8, 0.6, 38); wg.translate(-1, -0.6, 0); white.push(wg);
    const st = new THREE.BoxGeometry(4.5, 0.4, 14); st.translate(-19.5, 1.2, 0); white.push(st);
    for (const z of [-10, 10]) { const e = new THREE.CylinderGeometry(1.4, 1.2, 5, 10); e.rotateZ(Math.PI / 2); e.translate(1.5, -2.4, z); white.push(e); }
    const fin = new THREE.BoxGeometry(7, 9, 0.6); const pos = fin.attributes.position; for (let i = 0; i < pos.count; i++) if (pos.getY(i) > 0) pos.setX(i, pos.getX(i) - 4); fin.translate(-18, 6.5, 0); blue.push(fin);
    return [mergeGeometries(white), mergeGeometries(blue)];
  })();
  const mW = new THREE.MeshStandardMaterial({ color: 0xe9eef5, roughness: 0.45, metalness: 0.1 }), mB = new THREE.MeshStandardMaterial({ color: 0x2a6fd0, roughness: 0.5, emissive: 0x0a2a66, emissiveIntensity: 0.6 });
  const nav = [];
  for (let i = 0; i < 9; i++) {
    const z = -420 - i * 215, g = new THREE.Group(); g.add(new THREE.Mesh(airliner[0], mW), new THREE.Mesh(airliner[1], mB)); g.position.set(330, 5.4, z); scene.add(g);
    nav.push([330, 9.5, z, 4, 0.3, 0.2], [329, 4.8, z - 19, 3.5, 0.2, 0.2], [329, 4.8, z + 19, 0.2, 3.5, 0.4]);
  }
  { const g = new THREE.Group(); g.add(new THREE.Mesh(airliner[0], mW), new THREE.Mesh(airliner[1], mB)); g.position.set(-122, 5.4, -620); g.rotation.y = Math.PI / 2; scene.add(g); nav.push([-122, 9.5, -620, 4, 0.3, 0.2], [-141, 4.8, -620, 0.2, 3.5, 0.4], [-103, 4.8, -620, 3.5, 0.2, 0.2], [-122, 4, -640, 4, 4, 3.6]); }
  scene.add(points(nav, 2.6));
  // control tower + cargo side
  const twr = new THREE.Group();
  twr.add(new THREE.Mesh(new THREE.CylinderGeometry(5, 7.5, 96, 16), new THREE.MeshStandardMaterial({ color: 0x9aa6b8, roughness: 0.8 })));
  const cab = new THREE.Mesh(new THREE.CylinderGeometry(14, 10, 11, 20), basic(0x9ffff0, 1.7)); cab.position.y = 53; twr.add(cab);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(9, 15, 5, 20), new THREE.MeshStandardMaterial({ color: 0x8090a8 })); cap.position.y = 61; twr.add(cap);
  twr.position.set(-300, 48, -1350); scene.add(twr); scene.add(points([[-300, 118, -1350, 4, 0.25, 0.15]], 7));
  for (let i = 0; i < 9; i++) {
    const w = 120 + r() * 160, h = 18 + r() * 26, d = 100 + r() * 120, g = new THREE.BoxGeometry(w, h, d); { const uv = g.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * Math.round(w / 70), uv.getY(k) * 1); }
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: win[1], color: col(0xffffff, 0.6) })); m.position.set(-330 - r() * 320 - w / 2, h / 2, -300 - i * 420 - r() * 100); scene.add(m);
  }
  // distant city lights
  for (let i = 0; i < 2600; i++) { const a = r() * Math.PI * 2, d = 2600 + Math.pow(r(), 0.7) * 9000, warm = r() < 0.7, k = 1.2 + r() * 2; far.push([Math.cos(a) * d, 3 + r() * 50, Math.sin(a) * d - 2000, k, warm ? k * 0.75 : k, warm ? k * 0.4 : k * 1.2]); }
  scene.add(points(far, 11));
  // clouds to punch through
  const cloudMat = new THREE.SpriteMaterial({ map: softTex, color: col(0xe0b0a4, 0.6), transparent: true, opacity: 0.3, depthWrite: false, fog: false });
  for (let i = 0; i < 150; i++) { const s = new THREE.Sprite(cloudMat); const sc = 700 + r() * 1500; s.scale.set(sc, sc * 0.3, 1); s.position.set((r() - 0.5) * 9000, 420 + r() * 420, -1200 - r() * 7000); scene.add(s); }

  const wind = makeWind(); scene.add(wind);
  const pos = t => V(Math.sin(t * 1.3) * 0.6, 3.4 + 640 * Math.pow(P(t, 1.5, 3.0), 2.1), 235 - (95 * t + 235 * t * t));
  function update(t, camera) {
    const p = pos(t), q = pos(t + 0.22), speed = 95 + 470 * t, onGround = 1 - P(t, 1.5, 1.8);
    const sh = 0.05 + 0.22 * onGround * P(t, 0, 1.2);
    p.x += Math.sin(t * 91) * sh * 0.5; p.y += (Math.sin(t * 113) + Math.sin(t * 67 + 1)) * sh * 0.35;
    q.y += 6 + 60 * P(t, 1.55, 2.4); // rotate nose up
    setCam(camera, p, q, Math.sin(t * 2.1) * 0.02 + 0.1 * smooth(P(t, 1.8, 3.0)), 60 + 30 * smooth(P(t, 0, 2.4)));
    sky.position.copy(camera.position);
    scene.fog.density = 0.00021 + 0.0018 * Math.pow(P(t, 2.35, 3.0), 2);
    wind.userData.update(camera, 95 * t + 235 * t * t, 6 + speed * 0.03, 0.02 + 0.1 * P(t, 0.6, 2.4));
    return { blur: 0.02 + 0.16 * smooth(P(t, 0.2, 2.6)), bloom: 0.6, speed };
  }
  return { scene, update };
}

// ====================================================================
// SCENE 2 — above the clouds, hypersonic Pacific crossing
// ====================================================================
export function buildSpace() {
  const scene = new THREE.Scene();
  const sky = makeSky(); scene.add(sky); const su = sky.material.uniforms;
  const deck = new THREE.Mesh(new THREE.PlaneGeometry(90000, 90000), new THREE.ShaderMaterial({
    fog: false,
    uniforms: { uOff: { value: 0 }, cLit: { value: new THREE.Color() }, cShade: { value: new THREE.Color() }, cHor: { value: new THREE.Color() }, cSea: { value: new THREE.Color(0x020814) } },
    vertexShader: 'varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 vW; uniform float uOff; uniform vec3 cLit,cShade,cHor,cSea;
      float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
      float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.02; a*=.5; } return s; }
      void main(){ vec2 p=vec2(vW.x, vW.z-uOff)*0.00075; float d=fbm(p), e=fbm(p*2.7+3.1);
        float cov=smoothstep(0.34,0.62,d+e*0.25);
        vec3 c=mix(cShade,cLit,smoothstep(0.35,0.85,d+e*0.35)); c=mix(cSea,c,cov);
        float dist=length(vW-cameraPosition); c=mix(c,cHor,1.-exp(-pow(dist*0.000055,2.)));
        gl_FragColor=vec4(c,1.0); }`,
  }));
  deck.rotation.x = -Math.PI / 2; deck.position.y = -300; scene.add(deck); const du = deck.material.uniforms;
  // star streaks
  const r = rng(77), N = 1100, base = Array.from({ length: N }, () => ({ a: r() * Math.PI * 2, rad: 60 + Math.pow(r(), 0.6) * 2400, z: r(), c: r() }));
  const g = new THREE.BufferGeometry(), p = new Float32Array(N * 6), c = new Float32Array(N * 6);
  base.forEach((b, i) => { const k = b.c < 0.7 ? [0.7, 0.9, 1.3] : b.c < 0.9 ? [1.3, 1.3, 1.3] : [1.4, 0.8, 0.4]; c.set([...k, 0, 0, 0], i * 6); });
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  const streakMat = new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  const streaks = new THREE.LineSegments(g, streakMat); streaks.frustumCulled = false; scene.add(streaks);
  const K = { top: [[0, col(0x0c2a6a)], [0.42, col(0x00010a)], [0.62, col(0x00010a)], [1, col(0x1d226e)]], hor: [[0, col(0xffb080, 0.9)], [0.42, col(0x16306e)], [0.62, col(0x1a2a70)], [1, col(0xff7a3c, 0.95)]], lit: [[0, col(0xffd9c0)], [0.5, col(0x5a78c8, 0.6)], [1, col(0xffb27a)]], shade: [[0, col(0x4a5a90)], [0.5, col(0x0c163a)], [1, col(0x6a3a5a)]] };
  const dist = t => 2600 * (t - T.space) + 62000 * eInOut(P(t, T.space + 0.15, T.vegas - 0.15));
  function update(t, camera) {
    const u = P(t, T.space, T.vegas), hyper = Math.sin(Math.PI * P(t, T.space + 0.2, T.vegas - 0.2));
    lerpCol(su.cTop.value, K.top, u); lerpCol(su.cHor.value, K.hor, u); su.cBot.value.copy(su.cHor.value).multiplyScalar(0.6);
    su.sunCol.value.set(0xffc08a).multiplyScalar(1 - 0.9 * Math.sin(Math.PI * u)); su.sunDir.value.set(0.1, 0.06, -1); su.starAmt.value = 0.3 + 0.9 * Math.sin(Math.PI * u);
    lerpCol(du.cLit.value, K.lit, u); lerpCol(du.cShade.value, K.shade, u); du.cHor.value.copy(su.cHor.value); du.uOff.value = dist(t);
    const y = lerp(-235, 240, eOutCubic(P(t, T.space, T.space + 0.5))) - 500 * Math.pow(P(t, T.vegas - 0.32, T.vegas), 2);
    const pitch = lerp(0.42, 0.02, smooth(P(t, T.space, T.space + 0.5))) - 0.55 * smooth(P(t, T.vegas - 0.42, T.vegas));
    const pos = V(0, y, 0), tgt = V(0, y + Math.sin(pitch) * 100, -Math.cos(pitch) * 100);
    setCam(camera, pos, tgt, -Math.PI * 2 * eInOut(P(t, T.space + 0.22, T.vegas - 0.22)), 86 + 22 * hyper);
    sky.position.copy(camera.position);
    const d = dist(t), L = 5200, len = 12 + 900 * hyper;
    base.forEach((b, i) => { const z = -L + ((b.z * L + d * 0.35) % L + L) % L, x = Math.cos(b.a) * b.rad, yy = Math.sin(b.a) * b.rad * 0.7 + 260; p.set([x, yy, z, x, yy, z - len], i * 6); });
    g.attributes.position.needsUpdate = true; streakMat.opacity = 0.25 + 0.75 * hyper;
    return { blur: 0.08 + 0.32 * hyper, bloom: 0.7, speed: 2600 + 62000 * hyper };
  }
  return { scene, update };
}

// ====================================================================
// SCENE 3 — Mojave desert → Las Vegas Strip → CES hall (one continuous shot)
// ====================================================================
const HALL_Z = -7500;
function hTerrain(x, z) {
  const city = smooth(P(-z, 3420, 3760));
  const ax = Math.abs(x), corridor = smooth(P(ax, 55, 430));
  const n = fbm(x * 0.0015 + 3.1, z * 0.0015);
  let mesa = Math.pow(clamp(n * 1.25), 1.6) * 520 * corridor; mesa = lerp(mesa, Math.floor(mesa / 70) * 70, 0.55);
  const dunes = (vnoise(x * 0.011, z * 0.011) - 0.5) * 12 * smooth(P(ax, 12, 70));
  const ridge = 46 * Math.exp(-Math.pow((z + 3150) / 170, 2));
  return (mesa + dunes + ridge) * (1 - city);
}
export function buildVegas() {
  const scene = new THREE.Scene(); scene.fog = new THREE.FogExp2(0x9a4a30, 0.00016);
  const sky = makeSky(); scene.add(sky); const su = sky.material.uniforms;
  const hemi = new THREE.HemisphereLight(0x6a70c8, 0x40200f, 1.4); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xff9450, 3.2); sun.position.set(380, 150, -1000); scene.add(sun);
  const r = rng(2027);

  // ---- terrain ----
  const tg = new THREE.PlaneGeometry(9000, 5300, 300, 176); tg.rotateX(-Math.PI / 2); tg.translate(0, 0, -1650);
  { const pos = tg.attributes.position, cl = new Float32Array(pos.count * 3), c = new THREE.Color(), sand = col(0xc87a45), rock = col(0x9a4226), dark = col(0x070709);
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i), h = hTerrain(x, z); pos.setY(i, h - 0.3);
      c.copy(sand).lerp(rock, clamp(h / 160 + 0.25 * Math.sin(h * 0.11))).multiplyScalar(0.85 + 0.3 * hash2(x, z)).lerp(dark, smooth(P(-z, 3400, 3760))); cl.set([c.r, c.g, c.b], i * 3); }
    tg.setAttribute('color', new THREE.BufferAttribute(cl, 3)); tg.computeVertexNormals(); }
  scene.add(new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 1 })));
  const cityGround = new THREE.Mesh(new THREE.PlaneGeometry(26000, 9000), basic(0x050508)); cityGround.rotation.x = -Math.PI / 2; cityGround.position.set(0, -0.1, -8790); scene.add(cityGround);
  // distant mountains
  { const g = new THREE.CylinderGeometry(15000, 15000, 1, 160, 1, true), pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) if (pos.getY(i) > 0) { const a = Math.atan2(pos.getZ(i), pos.getX(i)); pos.setY(i, 500 + 1900 * fbm(a * 3.1 + 9, 1.7)); } else pos.setY(i, -50);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x090612, side: THREE.BackSide, fog: false })); m.position.z = -5500; scene.add(m); scene.userData.mount = m; }
  // ---- desert highway ----
  const roadTex = canvasTex(128, 256, (g, w, h) => { g.fillStyle = '#1b1a1d'; g.fillRect(0, 0, w, h); g.fillStyle = '#e8e2d0'; g.fillRect(6, 0, 4, h); g.fillRect(w - 10, 0, 4, h); g.fillStyle = '#f3b72a'; g.fillRect(w / 2 - 5, 0, 4, h * 0.6); g.fillRect(w / 2 + 1, 0, 4, h); }, true);
  { const pts = [], uv = [], idx = []; let k = 0;
    for (let z = 950; z >= -3760; z -= 20, k++) { const y = hTerrain(0, z) + 0.25; pts.push(-7.5, y, z, 7.5, y, z); uv.push(0, z / 36, 1, z / 36); if (k) idx.push(k * 2 - 2, k * 2 - 1, k * 2, k * 2 - 1, k * 2 + 1, k * 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
    scene.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: roadTex, color: col(0xffe0c0, 0.95), side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }))); }
  // poles + wires
  { const a = new THREE.CylinderGeometry(0.22, 0.3, 11, 6); a.translate(0, 5.5, 0); const b = new THREE.BoxGeometry(3.4, 0.25, 0.25); b.translate(0, 10.2, 0);
    const zs = []; for (let z = 900; z > -3700; z -= 85) zs.push(z);
    const im = new THREE.InstancedMesh(mergeGeometries([a, b]), basic(0x120b08), zs.length), M = new THREE.Matrix4(), w1 = [], w2 = [];
    zs.forEach((z, i) => { const y = hTerrain(17, z); M.makeTranslation(17, y, z); im.setMatrixAt(i, M); w1.push(V(15.5, y + 10.2, z)); w2.push(V(18.5, y + 10.2, z)); });
    scene.add(im); const lm = new THREE.LineBasicMaterial({ color: 0x100a08 }); scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(w1), lm), new THREE.Line(new THREE.BufferGeometry().setFromPoints(w2), lm)); }
  // joshua trees + rocks
  { const parts = []; const tr = new THREE.CylinderGeometry(0.3, 0.45, 4, 6); tr.translate(0, 2, 0); parts.push(tr);
    for (let i = 0; i < 4; i++) { const br = new THREE.CylinderGeometry(0.2, 0.26, 2.6, 5); br.translate(0, 1.3, 0); br.rotateZ(0.75); br.rotateY(i * 1.7); br.translate(0, 3.2 + (i % 2) * 0.5, 0); parts.push(br);
      const tuft = new THREE.IcosahedronGeometry(0.95, 0).toNonIndexed(); tuft.deleteAttribute('uv'); tuft.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(tuft.attributes.position.count * 2), 2)); tuft.translate(-1.9, 5.3 + (i % 2) * 0.5, 0); tuft.rotateY(i * 1.7); parts.push(tuft); }
    const top = new THREE.IcosahedronGeometry(1.0, 0).toNonIndexed(); top.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(top.attributes.position.count * 2), 2)); top.translate(0, 4.6, 0); parts.push(top);
    const jg = mergeGeometries(parts.map(g => g.index ? g.toNonIndexed() : g)); jg.computeVertexNormals();
    const n = 620, im = new THREE.InstancedMesh(jg, new THREE.MeshStandardMaterial({ color: 0x3a3a20, roughness: 1, flatShading: true }), n), D = new THREE.Object3D();
    for (let i = 0; i < n; i++) { let x, z, h, tries = 0; do { x = (r() < 0.5 ? -1 : 1) * (20 + Math.pow(r(), 1.6) * 600); z = 900 - r() * 4250; h = hTerrain(x, z); } while (h > 30 && tries++ < 8);
      D.position.set(x, h - 0.3, z); D.rotation.y = r() * 6.28; D.scale.setScalar(0.9 + r() * 1.5); D.updateMatrix(); im.setMatrixAt(i, D.matrix); }
    scene.add(im);
    const rk = new THREE.IcosahedronGeometry(1, 0), rn = 520, rm = new THREE.InstancedMesh(rk, new THREE.MeshStandardMaterial({ color: 0x8a4428, roughness: 1, flatShading: true }), rn);
    for (let i = 0; i < rn; i++) { const x = (r() < 0.5 ? -1 : 1) * (11 + Math.pow(r(), 1.4) * 500), z = 900 - r() * 4250; D.position.set(x, hTerrain(x, z), z); D.rotation.set(r() * 3, r() * 3, r() * 3); D.scale.set(0.8 + r() * 5, 0.6 + r() * 3, 0.8 + r() * 5); D.updateMatrix(); rm.setMatrixAt(i, D.matrix); }
    scene.add(rm); }
  // highway traffic + welcome sign
  { const cars = []; for (let i = 0; i < 16; i++) { const z = 300 - i * 260 - r() * 120, y = hTerrain(0, z) + 0.9; for (const dx of [-0.8, 0.8]) { cars.push([3.6 + dx, y, z, 3, 0.2, 0.12]); cars.push([-3.6 + dx, y, z - 130, 2.6, 2.4, 2.0]); } } scene.add(points(cars, 1.6)); }
  const welcome = new THREE.Group();
  { const tex = canvasTex(1024, 640, (g, w, h) => {
      g.fillStyle = '#f6f3ea'; g.beginPath(); g.moveTo(60, h * 0.5); g.quadraticCurveTo(w * 0.5, -h * 0.12, w - 60, h * 0.5); g.quadraticCurveTo(w * 0.5, h * 1.12, 60, h * 0.5); g.fill();
      g.strokeStyle = '#ffcf3a'; g.lineWidth = 16; g.stroke();
      g.textAlign = 'center'; g.textBaseline = 'middle';
      'WELCOME'.split('').forEach((ch, i) => { const x = w / 2 + (i - 3) * 86; g.fillStyle = '#ffffff'; g.strokeStyle = '#d0202a'; g.lineWidth = 6; g.beginPath(); g.arc(x, h * 0.3, 36, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#d0202a'; g.font = "900 46px 'Mont',sans-serif"; g.fillText(ch, x, h * 0.3 + 3); });
      g.fillStyle = '#1b3fa8'; g.font = "700 40px 'Mont',sans-serif"; g.fillText('TO', w / 2, h * 0.445);
      g.fillStyle = '#d0202a'; g.font = "900 122px 'Mont',sans-serif"; g.fillText('LAS VEGAS', w / 2, h * 0.585);
      g.fillStyle = '#1b3fa8'; g.font = "700 46px 'Mont',sans-serif"; g.letterSpacing = '14px'; g.fillText('NEVADA', w / 2 + 7, h * 0.745);
    });
    const s = new THREE.Mesh(new THREE.PlaneGeometry(34, 21.25), new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.5, color: col(0xffffff, 1.25), side: THREE.DoubleSide, fog: false })); s.position.y = 19; welcome.add(s);
    for (const x of [-9, 9]) welcome.add(box(0.9, 16, 0.9, basic(0xd8d8e0, 0.5), x, 6, -0.6));
    const star = []; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; star.push([Math.cos(a) * 2.2, 32 + Math.sin(a) * 2.2, 0, 4, 0.6, 0.4]); } star.push([0, 32, 0, 5, 4, 2]); welcome.add(points(star, 2.5));
    welcome.position.set(27, 0, -3890); welcome.rotation.y = -0.3; scene.add(welcome); }
  // city glow dome behind the ridge
  const glowMat = new THREE.SpriteMaterial({ map: softTex, color: col(0xff5aa0, 1.0), transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  const cityGlow = new THREE.Sprite(glowMat); cityGlow.scale.set(14000, 3600, 1); cityGlow.position.set(0, 300, -11500); scene.add(cityGlow);

  // ---- the Strip ----
  const NEON = [0xff2d95, 0x2de2ff, 0xffd23f, 0xff6b1a, 0xa45bff, 0x3dff9a, 0xff3b3b, 0x4f7bff];
  const wins = [windowTex(11, ['#ffcf8a', '#ffe7b8', '#ffb060']), windowTex(12, ['#9fd8ff', '#d8f0ff', '#6ab8ff']), windowTex(13, ['#ffd0ff', '#ff8ad0', '#ffe7b8']), windowTex(14, ['#ffe7b8', '#9fd8ff', '#ffffff', '#ffcf8a'])];
  const winMats = wins.map(m => new THREE.MeshBasicMaterial({ map: m, color: col(0xffffff, 0.8) })), roofMat = basic(0x07070c);
  const stripRoad = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#101014'; g.fillRect(0, 0, w, h); g.fillStyle = '#d8d8d0'; for (const x of [44, 86, 170, 212]) g.fillRect(x - 2, 0, 3, h * 0.5); g.fillStyle = '#f3b72a'; g.fillRect(124, 0, 3, h); g.fillRect(130, 0, 3, h); g.fillStyle = '#e8e8e8'; g.fillRect(3, 0, 4, h); g.fillRect(w - 7, 0, 4, h); }, true);
  stripRoad.repeat.set(1, 3760 / 30);
  { const m = new THREE.Mesh(new THREE.PlaneGeometry(60, 3760), new THREE.MeshBasicMaterial({ map: stripRoad, color: col(0xffffff, 0.75), polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); m.rotation.x = -Math.PI / 2; m.position.set(0, 0.1, -3740 - 1880); scene.add(m);
    for (const x of [-37, 37]) { const s = new THREE.Mesh(new THREE.PlaneGeometry(14, 3300), basic(0x26222a, 1, { polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); s.rotation.x = -Math.PI / 2; s.position.set(x, 0.12, -5450); scene.add(s); } }
  const bands = [], spill = [], signSpots = [], rooftops = [];
  const landmarks = [[-1, -4480, -4200], [1, -5120, -4880], [-1, -5690, -5510], [1, -6520, -6190]];
  const addBuilding = (x, z, w, h, d, k = 1) => {
    const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, nrm = g.attributes.normal;
    for (let i = 0; i < uv.count; i++) { const span = Math.abs(nrm.getX(i)) > 0.5 ? d : w; uv.setXY(i, Math.round(span / 30) * uv.getX(i), Math.round(h / 46) * uv.getY(i)); }
    const wm = winMats[Math.floor(r() * 4)]; const m = new THREE.Mesh(g, [wm, wm, roofMat, roofMat, wm, wm]); m.position.set(x, h / 2, z); scene.add(m);
    const c = NEON[Math.floor(r() * NEON.length)];
    bands.push([x, h + 1, z, w + 2.5, 2.4, d + 2.5, c, 2.2 * k]); scene.add(box(w, 0.8, d, roofMat, x, h + 2.3, z));
    if (r() < 0.7) bands.push([x, h * (0.3 + r() * 0.4), z, w + 1.6, 1.6, d + 1.6, NEON[Math.floor(r() * NEON.length)], 1.6 * k]);
    if (r() < 0.6) for (const sx of [-1, 1]) for (const sz of [-1, 1]) bands.push([x + sx * w / 2, h / 2, z + sz * d / 2, 1.4, h, 1.4, c, 1.5 * k]);
    return c;
  };
  for (const side of [-1, 1]) {
    let z = -3990;
    while (z > -6880) {
      const d = 70 + r() * 90, w = 70 + r() * 80, h = z < -6150 ? 50 + r() * 60 : 70 + Math.pow(r(), 1.4) * 250, zc = z - d / 2;
      const lm = landmarks.some(l => l[0] === side && zc - d / 2 < l[2] && zc + d / 2 > l[1]);
      if (!lm) {
        const x = side * (50 + w / 2 + r() * 14), c = addBuilding(x, zc, w, h, d);
        spill.push([side * 46, zc, c]); signSpots.push([side, x - side * w / 2, zc + d / 2, h, c]); rooftops.push([x, h, zc]);
      }
      z -= d + 8 + r() * 26;
    }
    for (let i = 0; i < 46; i++) { const w = 90 + r() * 120, h = 110 + r() * 330, d = 90 + r() * 120; addBuilding(side * (300 + Math.pow(r(), 1.3) * 1500 + w / 2), -4000 - r() * 2900, w, h, d, 0.8); }
  }
  { const carpet = []; for (let i = 0; i < 5200; i++) { const x = (r() - 0.5) * 9000, z = -3850 - r() * 5200; if (Math.abs(x) < 60) continue; const k = 1 + r() * 1.6, w = r(); carpet.push([x, 2 + r() * 14, z, k, w < 0.6 ? k * 0.72 : k * 0.9, w < 0.6 ? k * 0.35 : w < 0.8 ? k * 1.2 : k * 0.5]); } scene.add(points(carpet, 5)); }
  // neon bands (instanced, HDR colours)
  { const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ fog: false }), bands.length), D = new THREE.Object3D();
    bands.forEach((b, i) => { D.position.set(b[0], b[1], b[2]); D.scale.set(b[3], b[4], b[5]); D.updateMatrix(); im.setMatrixAt(i, D.matrix); im.setColorAt(i, col(b[6], b[7])); }); scene.add(im); }
  // coloured light spill on the street
  for (const [x, z, c] of spill) { const m = new THREE.Mesh(new THREE.PlaneGeometry(130, 150), new THREE.MeshBasicMaterial({ map: softTex, color: col(c, 0.2), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.rotation.x = -Math.PI / 2; m.position.set(x, 0.3, z); scene.add(m); }
  // blade signs facing the oncoming viewer
  const WORDS = ['CASINO', 'HOTEL', 'RESORT', 'JACKPOT', 'LIVE SHOW', '777', 'OPEN 24H', 'LUCKY', 'GRAND', 'ROYALE', 'CES 2027', 'WELCOME CES'];
  const signTex = WORDS.map((wd, i) => { const c = '#' + new THREE.Color(NEON[i % NEON.length]).getHexString(), ces = wd.includes('CES');
    return textTex([{ t: wd, size: wd.length > 8 ? 108 : 150, color: ces ? '#ffffff' : c, y: 0.53, ls: 6, glow: c }], { w: 1024, h: 256, bg: ces ? '#0a1640' : '#07060c', border: c, bulbs: '#fff3c0' }); });
  signSpots.forEach((s, i) => { if (i % 2 && r() < 0.5) return; const k = Math.floor(r() * WORDS.length), wd = 40 + r() * 16, m = new THREE.Mesh(new THREE.PlaneGeometry(wd, wd / 4), new THREE.MeshBasicMaterial({ map: signTex[k], color: col(0xffffff, 1.5), side: THREE.DoubleSide, fog: false }));
    m.position.set(s[1] - s[0] * (wd * 0.42 - 6), Math.min(s[3] * 0.6, 26 + r() * 44), s[2] + 1.5 + r() * 3); m.rotation.y = -s[0] * 0.28; scene.add(m); });
  // palms with light-wrapped trunks, street lamps
  { const trunk = new THREE.CylinderGeometry(0.28, 0.42, 13, 6); trunk.translate(0, 6.5, 0); const fr = [];
    for (let i = 0; i < 8; i++) { const f = new THREE.ConeGeometry(1.5, 9, 4); f.scale(1, 1, 0.22); f.translate(0, 4.5, 0); f.rotateZ(-1.15 - (i % 2) * 0.3); f.rotateY(i / 8 * 6.283); f.translate(0, 13, 0); fr.push(f); }
    const zs = []; for (let z = -3980; z > -7000; z -= 46) zs.push(z);
    const tm = new THREE.InstancedMesh(trunk, new THREE.MeshBasicMaterial({ color: col(0xffa040, 1.1), fog: false }), zs.length * 2), fm = new THREE.InstancedMesh(mergeGeometries(fr), basic(0x0e3a1c, 0.7), zs.length * 2), M = new THREE.Matrix4(), lamps = [];
    zs.forEach((z, i) => { [-1, 1].forEach((sx, j) => { M.makeTranslation(sx * 33, 0, z); tm.setMatrixAt(i * 2 + j, M); fm.setMatrixAt(i * 2 + j, M); lamps.push([sx * 31, 11, z - 23, 2.4, 2.0, 1.3]); }); });
    scene.add(tm, fm, points(lamps, 3)); }
  // traffic light-trails
  const carN = 300, carM = new THREE.InstancedMesh(new THREE.BoxGeometry(1.3, 0.45, 7), new THREE.MeshBasicMaterial({ fog: false }), carN), carD = Array.from({ length: carN }, (_, i) => ({ lane: i % 6, z: r() * 3000, v: 26 + r() * 14 }));
  carD.forEach((c, i) => carM.setColorAt(i, c.lane < 3 ? col(0xfff0d0, 1.6) : col(0xff1a10, 2.0))); scene.add(carM);
  // --- landmarks ---
  // pyramid with sky beam
  { const g = new THREE.ConeGeometry(165, 140, 4); g.rotateY(Math.PI / 4); const m = new THREE.Mesh(g, basic(0x0a0912)); m.position.set(-250, 70, -4340); scene.add(m);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: col(0xffd88a, 3), fog: false })); e.position.copy(m.position); scene.add(e);
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(5, 9, 5000, 12, 1, true), additive(0xcfe0ff, 1.6, 0.55)); beam.position.set(-250, 140 + 2500, -4340); scene.add(beam); scene.add(points([[-250, 142, -4340, 5, 5, 6]], 34)); }
  // observation wheel
  const wheel = new THREE.Group();
  { wheel.add(new THREE.Mesh(new THREE.TorusGeometry(84, 1.3, 8, 80), basic(0xff3bd0, 3, { fog: false })), new THREE.Mesh(new THREE.TorusGeometry(76, 0.7, 6, 80), basic(0x4fd8ff, 2.5, { fog: false })));
    const sp = [], cab = []; for (let i = 0; i < 28; i++) { const a = i / 28 * 6.283; if (i % 2 === 0) sp.push(V(0, 0, 0), V(Math.cos(a) * 84, Math.sin(a) * 84, 0)); cab.push([Math.cos(a) * 88, Math.sin(a) * 88, 0, 1.5, 3.5, 4]); }
    wheel.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(sp), new THREE.LineBasicMaterial({ color: col(0xa45bff, 1.6), fog: false })), points(cab, 9));
    wheel.position.set(235, 96, -5000); wheel.rotation.y = 0.35; scene.add(wheel);
    for (const sx of [-1, 1]) { const leg = box(3, 104, 3, basic(0x2a2a36), 235 + sx * 22, 48, -5000 - 12); leg.rotation.z = sx * 0.22; scene.add(leg); } }
  // observation tower
  { const tx = -250, tz = -5600; scene.add(new THREE.Mesh(new THREE.CylinderGeometry(6, 13, 330, 12), basic(0x24242e)).translateX(tx).translateY(165).translateZ(tz));
    const pod = new THREE.Mesh(new THREE.CylinderGeometry(30, 15, 38, 28), new THREE.MeshBasicMaterial({ map: wins[3], color: col(0xffffff, 1.8) })); pod.position.set(tx, 340, tz); scene.add(pod);
    for (const [y, rad, c] of [[322, 16.5, 0x2de2ff], [360, 31, 0xff2d95], [366, 22, 0xffd23f]]) { const t = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.9, 6, 48), basic(c, 3, { fog: false })); t.rotation.x = Math.PI / 2; t.position.set(tx, y, tz); scene.add(t); }
    scene.add(box(1.6, 90, 1.6, basic(0x34343c), tx, 410, tz)); scene.add(points([[tx, 458, tz, 6, 0.3, 0.2]], 30)); }
  // LED sphere
  const sphere = new THREE.Mesh(new THREE.SphereGeometry(112, 56, 36), new THREE.MeshBasicMaterial({ fog: false, color: col(0xffffff, 1.15), map: canvasTex(2048, 1024, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#1b1fd0'); gr.addColorStop(0.35, '#b01ad0'); gr.addColorStop(0.7, '#ff5a1a'); gr.addColorStop(1, '#1b1fd0'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(255,255,255,${0.05 + (i % 5) * 0.03})`; g.lineWidth = 10; g.beginPath(); g.arc((i * 137) % w, (i * 71) % h, 60 + (i % 7) * 40, 0, 7); g.stroke(); }
    g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = "900 270px 'Mont',sans-serif"; g.fillText('CES 2027', w * 0.25, h * 0.5); g.fillText('CES 2027', w * 0.75, h * 0.5);
    g.fillStyle = 'rgba(0,0,0,0.33)'; for (let y = 0; y < h; y += 8) g.fillRect(0, y, w, 2); for (let x = 0; x < w; x += 8) g.fillRect(x, 0, 2, h);
  }) }));
  sphere.position.set(250, 104, -6350); scene.add(sphere);
  // sweeping searchlights
  const beams = [];
  { const g = new THREE.CylinderGeometry(22, 1.5, 900, 12, 1, true); g.translate(0, 450, 0);
    for (let i = 0; i < 12; i++) { const rt = rooftops[Math.floor(r() * rooftops.length)], b = new THREE.Mesh(g, additive(i % 3 ? 0xbfd8ff : 0xffb0e0, 1.0, 0.1)); b.position.set(rt[0], rt[1], rt[2]); b.userData = { a: r() * 6.28, s: 0.6 + r() * 0.9, t: 0.25 + r() * 0.35 }; scene.add(b); beams.push(b); } }

  // ---- CES hall ----
  { const hall = new THREE.Group(); hall.position.set(0, 0, HALL_Z); scene.add(hall);
    const hg = new THREE.BoxGeometry(900, 92, 340), uv = hg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 22, uv.getY(i) * 2);
    hall.add(new THREE.Mesh(hg, new THREE.MeshBasicMaterial({ map: wins[1], color: col(0x6f9fff, 0.55) })).translateY(46).translateZ(-171));
    hall.add(box(980, 5, 150, basic(0xdfe9ff, 0.22), 0, 99, -30)); hall.add(box(980, 1.6, 2, basic(0x8fe6ff, 2.2, { fog: false }), 0, 96, 45.5));
    const sign = new THREE.Mesh(new THREE.PlaneGeometry(380, 95), new THREE.MeshBasicMaterial({ fog: false, color: col(0xffffff, 1.35), map: canvasTex(2048, 512, (g, w, h) => {
      g.fillStyle = '#04102e'; g.fillRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle';
      g.font = "900 330px 'Mont',sans-serif"; g.letterSpacing = '14px'; g.fillStyle = '#ffffff'; g.fillText('CES', w * 0.3, h * 0.52);
      const og = g.createLinearGradient(0, h * 0.2, 0, h * 0.85); og.addColorStop(0, '#ffd66b'); og.addColorStop(1, '#ff5a10'); g.fillStyle = og; g.fillText('2027', w * 0.7, h * 0.52);
      g.fillStyle = 'rgba(0,0,0,0.28)'; for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 2);
      g.strokeStyle = '#2de2ff'; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
    }) })); sign.position.set(0, 139, -6); hall.add(sign);
    hall.add(box(388, 3, 3, basic(0x6a7890, 0.6), 0, 92, -6)); for (const x of [-150, 150]) hall.add(box(4, 10, 4, basic(0x6a7890, 0.6), x, 94, -6));
    // entrance portal
    hall.add(new THREE.Mesh(new THREE.PlaneGeometry(96, 40), basic(0xcfeeff, 3.2, { fog: false })).translateY(20).translateZ(1));
    for (const [x, y, w, h] of [[-50, 21, 4, 46], [50, 21, 4, 46], [0, 43, 104, 4]]) hall.add(box(w, h, 3, basic(0xff6b1a, 2.4, { fog: false }), x, y, 2));
    const pg = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex, color: col(0x9fdcff, 1.0), transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); pg.scale.set(420, 200, 1); pg.position.set(0, 24, 12); hall.add(pg);
    // LED fins
    const fins = []; for (let x = -440; x <= 440; x += 13) if (Math.abs(x) > 62) fins.push(x);
    const fm = new THREE.InstancedMesh(new THREE.BoxGeometry(1.6, 84, 1.2), new THREE.MeshBasicMaterial({ fog: false }), fins.length), M = new THREE.Matrix4();
    fins.forEach((x, i) => { M.makeTranslation(x, 46, 1); fm.setMatrixAt(i, M); }); hall.add(fm); scene.userData.fins = { fm, fins };
    // plaza: guide lights, banners, sky beams
    const guide = []; for (let z = 520; z > 20; z -= 22) for (const sx of [-1, 1]) { guide.push([sx * (52 + z * 0.06), 0.8, z, 2.4, 2.4, 2.1]); guide.push([sx * (16 + z * 0.02), 0.5, z, 0.2, 1.8, 2.6]); } hall.add(points(guide, 2.6));
    const plaza = new THREE.Mesh(new THREE.PlaneGeometry(900, 640), basic(0x0b0d16, 1, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.08, 300); hall.add(plaza);
    const banTex = [0, 1].map(k => canvasTex(128, 512, (g, w, h) => { g.fillStyle = k ? '#ff6b1a' : '#0a2a8a'; g.fillRect(0, 0, w, h); g.save(); g.translate(w / 2, h / 2); g.rotate(-Math.PI / 2); g.fillStyle = '#fff'; g.font = "900 84px 'Mont',sans-serif"; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('CES 2027', 0, 4); g.restore(); }));
    for (let i = 0; i < 9; i++) for (const sx of [-1, 1]) { const z = 500 - i * 55, x = sx * (86 + z * 0.07); hall.add(box(0.7, 34, 0.7, basic(0x555c6a), x, 17, z)); const b = new THREE.Mesh(new THREE.PlaneGeometry(7, 26), new THREE.MeshBasicMaterial({ map: banTex[(i + (sx > 0)) % 2], color: col(0xffffff, 1.5), side: THREE.DoubleSide, fog: false })); b.position.set(x - sx * 4.2, 20, z); hall.add(b); }
    const bg = new THREE.CylinderGeometry(34, 2, 1500, 12, 1, true); bg.translate(0, 750, 0);
    for (let i = 0; i < 8; i++) { const b = new THREE.Mesh(bg, additive(i % 2 ? 0x8fdcff : 0xffb070, 1.0, 0.11)); b.position.set(-385 + i * 110, 96, -60); b.userData = { a: i * 0.8, s: 0.9, t: 0.3, hall: true }; hall.add(b); beams.push(b); }
    for (const sx of [-1, 1]) { const g2 = new THREE.BoxGeometry(520, 60, 260), u2 = g2.attributes.uv; for (let i = 0; i < u2.count; i++) u2.setXY(i, u2.getX(i) * 14, u2.getY(i) * 1.5); hall.add(new THREE.Mesh(g2, winMats[1]).translateX(sx * 740).translateY(30).translateZ(-160)); } }

  const wind = makeWind(260, 9);
  scene.add(wind);
  const KEYS = [[4.5, 0, 430, 260], [4.85, 0, 92, -420], [5.25, 9, 16, -1300], [5.75, -7, 13, -2350], [6.15, 0, 68, -3200], [6.5, 0, 25, -3940], [6.9, 6, 20, -4480], [7.4, -16, 34, -5150], [7.9, 14, 62, -5800], [8.4, 0, 175, -6400], [8.95, 0, 150, -6900], [9.55, 0, 42, -7310], [9.97, 0, 16, HALL_Z + 2], [10.25, 0, 16, HALL_Z - 150]];
  const pos = t => V(...hermite(KEYS, t));
  const K = { top: [[0, col(0x252c80)], [0.5, col(0x0b0a30)], [1, col(0x03030c)]], hor: [[0, col(0xff7d3a, 0.95)], [0.5, col(0xc23a6e, 0.75)], [1, col(0x5a2478, 0.6)]], fog: [[0, col(0xa04a30)], [0.5, col(0x4a1f48)], [1, col(0x120a22)]] };
  const D = new THREE.Object3D(), tmpC = new THREE.Color(), portal = V(0, 17, HALL_Z);
  function update(t, camera) {
    const p = pos(t), q = pos(t + 0.17).lerp(portal, smooth(P(t, 8.75, 9.35)));
    if (t < 6.1) q.y -= 4 * P(t, 4.9, 5.3) * (1 - P(t, 5.7, 6.1));
    const vx = pos(t + 0.1).x - pos(t - 0.1).x, speed = pos(t + 0.02).distanceTo(pos(t - 0.02)) / 0.04;
    const fov = lerp(lerp(88, 80, P(t, 6.3, 7.0)), 96, smooth(P(t, 9.3, 9.97)));
    setCam(camera, p, q, clamp(-vx * 0.035, -0.5, 0.5) + 0.06 * Math.sin(t * 1.7), fov);
    sky.position.copy(camera.position);
    const u = clamp(P(t, 5.8, 6.9) * 0.5 + P(t, 6.8, 7.9) * 0.5);
    lerpCol(su.cTop.value, K.top, u); lerpCol(su.cHor.value, K.hor, u); lerpCol(scene.fog.color, K.fog, u); su.cBot.value.copy(scene.fog.color);
    su.sunDir.value.set(0.36, lerp(0.085, -0.05, u), -1); su.sunCol.value.set(0xffb070).multiplyScalar(1.1 * (1 - u)); su.starAmt.value = 0.15 + 0.85 * u;
    sun.intensity = 3.2 * (1 - u * 0.9); hemi.intensity = 1.4 - 0.7 * u; scene.fog.density = lerp(0.00016, 0.00011, u);
    glowMat.opacity = 0.42 - 0.2 * u; scene.userData.mount.material.color.set(0x241028).lerp(tmpC.set(0x090612), u);
    wheel.rotation.z = t * 0.35; sphere.rotation.y = -t * 0.9 - 1.2;
    for (const b of beams) { const a = b.userData.a + t * b.userData.s; b.rotation.set(Math.sin(a) * b.userData.t, 0, Math.cos(a * 0.8) * b.userData.t); }
    const { fm, fins } = scene.userData.fins;
    fins.forEach((x, i) => { const w = 0.5 + 0.5 * Math.sin(t * 9 - Math.abs(x) * 0.035); fm.setColorAt(i, tmpC.set(x < 0 ? 0x2de2ff : 0xff7a2a).lerp(col(0xffffff), 0.25).multiplyScalar(0.35 + 1.5 * w * w)); }); fm.instanceColor.needsUpdate = true;
    carD.forEach((c, i) => { const dir = c.lane < 3 ? 1 : -1, x = c.lane < 3 ? -(5 + c.lane * 8.5) : 5 + (c.lane - 3) * 8.5; D.position.set(x, 0.9, -3990 - (((c.z - dir * c.v * t) % 2950) + 2950) % 2950); D.updateMatrix(); carM.setMatrixAt(i, D.matrix); }); carM.instanceMatrix.needsUpdate = true;
    wind.userData.update(camera, t * 1600, 10 + speed * 0.012, 0.055 * (1 - P(t, 9.4, 9.9)));
    return { blur: 0.15 - 0.07 * P(t, 6.4, 7.0) + 0.22 * smooth(P(t, 9.2, 9.97)), bloom: lerp(0.6, 0.55, u), speed };
  }
  return { scene, update, pos, hTerrain };
}

// ====================================================================
// SCENE 4 — inside the exhibition: decelerate into the title
// ====================================================================
export function buildHall() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x02040a); scene.fog = new THREE.FogExp2(0x02040a, 0.0011);
  const r = rng(404), D = new THREE.Object3D();
  const screens = [0, 1, 2].map(k => canvasTex(256, 144, (g, w, h) => {
    g.fillStyle = '#060a14'; g.fillRect(0, 0, w, h); const q = rng(50 + k); g.fillStyle = '#ffffff';
    if (k === 0) for (let i = 0; i < 14; i++) { const bh = 20 + q() * 90; g.fillRect(16 + i * 16, h - 16 - bh, 10, bh); }
    if (k === 1) { g.strokeStyle = '#fff'; g.lineWidth = 4; g.beginPath(); for (let i = 0; i <= 16; i++) g.lineTo(12 + i * 14.5, 30 + q() * 84); g.stroke(); g.fillRect(12, 12, 90, 8); }
    if (k === 2) { g.lineWidth = 8; g.strokeStyle = '#fff'; g.beginPath(); g.arc(72, 72, 44, -1.5, 3.2); g.stroke(); for (let i = 0; i < 5; i++) g.fillRect(140, 28 + i * 20, 40 + q() * 60, 8); }
    g.strokeStyle = '#ffffff'; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4);
  }));
  screens.forEach((tex, k) => {
    const n = 70, im = new THREE.InstancedMesh(new THREE.PlaneGeometry(16, 9), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }), n);
    for (let i = 0; i < n; i++) { const side = r() < 0.5 ? -1 : 1, s = 3 + r() * 5; D.position.set(side * (120 + r() * 260), -30 + r() * 190, -40 - r() * 2100); D.rotation.set(0, -side * (0.5 + r() * 0.5), 0); D.scale.setScalar(s); D.updateMatrix(); im.setMatrixAt(i, D.matrix);
      im.setColorAt(i, col([0x2de2ff, 0xff6b1a, 0x7fa8ff, 0xffffff][Math.floor(r() * 4)], 0.14 + r() * 0.42)); }
    scene.add(im);
  });
  // square gates + ceiling light rails + floor grid
  for (let i = 0; i < 16; i++) { const t = new THREE.Mesh(new THREE.TorusGeometry(190 + (i % 2) * 14, 1.5, 4, 4), basic(i % 2 ? 0xff6b1a : 0x2de2ff, 0.9)); t.rotation.z = Math.PI / 4; t.scale.y = 0.62; t.position.set(0, 55, -60 - i * 130); scene.add(t); }
  for (const x of [-190, -64, 64, 190]) scene.add(box(2.2, 1.2, 2400, basic(0xbfe4ff, 1.2), x, 150, -1150));
  const grid = new THREE.GridHelper(5000, 100, 0x2de2ff, 0x1a4a7a); grid.position.set(0, -38, -1200); grid.material.transparent = true; grid.material.opacity = 0.3; scene.add(grid);
  const dust = []; for (let i = 0; i < 900; i++) { const k = 0.4 + r() * 1.0; dust.push([(r() - 0.5) * 700, -30 + r() * 200, -r() * 2300, k * 0.6, k, k * 1.3]); } scene.add(points(dust, 2.2));
  const wind = makeWind(200, 17); scene.add(wind);
  function update(t, camera) {
    const u = P(t, T.hall, T.end), z = -1500 * (1 - Math.pow(1 - u, 3.2)) - 26 * u, speed = 1500 * 3.2 * Math.pow(1 - u, 2.2) / (T.end - T.hall);
    setCam(camera, V(0, 34 + 6 * u, z), V(0, 40, z - 200), 0.12 * Math.pow(1 - u, 2), lerp(96, 62, eOutCubic(P(t, T.hall, T.hall + 1.1))));
    wind.userData.update(camera, -z, 4 + speed * 0.02, 0.1 * Math.pow(1 - u, 2));
    return { blur: 0.3 * Math.pow(1 - P(t, T.hall, T.hall + 1.0), 2), bloom: 0.5, speed };
  }
  return { scene, update };
}
