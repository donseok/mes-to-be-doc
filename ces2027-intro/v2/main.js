import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { T, buildICN, buildSpace, buildVegas, buildHall, clamp } from './world.js';
import { drawOverlay } from './overlay.js';

const W = 1920, H = 1080, DUR = T.end;
const qs = new URLSearchParams(location.search);
const SCALE = Number(qs.get('scale') || 1), MSAA = Number(qs.get('msaa') ?? 4);
const out = document.getElementById('c'), X = out.getContext('2d');

const SpeedFX = {
  uniforms: { tDiffuse: { value: null }, uBlur: { value: 0 }, uCA: { value: 0.0025 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uBlur,uCA; varying vec2 vUv;
    void main(){ vec2 c=vUv-0.5; float d=length(c); float s=uBlur*smoothstep(0.04,0.75,d);
      vec3 acc=vec3(0.); float tot=0.;
      for(int i=0;i<22;i++){ float f=float(i)/21.; float k=1.-s*f; float w=1.-f*0.6;
        acc.r+=texture2D(tDiffuse,0.5+c*k*(1.+uCA*(1.+8.*s))).r*w; acc.g+=texture2D(tDiffuse,0.5+c*k).g*w; acc.b+=texture2D(tDiffuse,0.5+c*k*(1.-uCA*(1.+8.*s))).b*w; tot+=w; }
      gl_FragColor=vec4(acc/tot,1.0); }`,
};

async function init() {
  await document.fonts.ready;
  await Promise.all([document.fonts.load("900 40px 'Mont'"), document.fonts.load("700 40px 'Mont'"), document.fonts.load("900 40px 'Pret'", '참'), document.fonts.load("700 40px 'Pret'", '참'), document.fonts.load("500 40px 'Pret'", '참')]);
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(W * SCALE, H * SCALE, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.92;
  const camera = new THREE.PerspectiveCamera(70, W / H, 1.2, 60000);
  const scenes = { icn: buildICN(), space: buildSpace(), vegas: buildVegas(), hall: buildHall() };
  const rt = new THREE.WebGLRenderTarget(W * SCALE, H * SCALE, { type: THREE.HalfFloatType, samples: MSAA });
  const composer = new EffectComposer(renderer, rt);
  const rp = new RenderPass(scenes.icn.scene, camera); composer.addPass(rp);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W * SCALE, H * SCALE), 0.6, 0.55, 1.0); composer.addPass(bloom);
  const fx = new ShaderPass(SpeedFX); composer.addPass(fx);
  composer.addPass(new OutputPass());

  function render(t) {
    t = clamp(t, 0, DUR - 1e-4);
    const sc = t < T.space ? scenes.icn : t < T.vegas ? scenes.space : t < T.hall ? scenes.vegas : scenes.hall;
    const st = sc.update(t, camera);
    rp.scene = sc.scene; bloom.strength = st.bloom; fx.uniforms.uBlur.value = st.blur;
    composer.render();
    X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; X.filter = 'none';
    X.drawImage(renderer.domElement, 0, 0, W, H);
    drawOverlay(X, t);
  }
  window.renderFrame = render; window.DUR = DUR; window.scenes = scenes; window.READY = true;
  if (qs.has('render')) return;
  let t0 = null; const LOOP = DUR + 1;
  const tick = now => { if (t0 === null) t0 = now; render(Math.min(DUR, ((now - t0) / 1000) % LOOP)); requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
}
init().catch(e => { console.error(e.stack || e); window.FAILED = String(e.stack || e); });
