'use strict';
/* 描画の土台・部品の配置・空と時間帯。座標: x = 東, n = 北（three.js では z = -n）, y = 高さ。単位はメートル */
const $ = id => document.getElementById(id);
if (!window.THREE) { $('best').textContent = '3D表示の部品を読み込めませんでした。通信を確認して開き直してください。'; throw new Error('three.js missing'); }
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, pick = a => a[Math.floor(rnd() * a.length)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), mod = (a, b) => ((a % b) + b) % b, E = Math.PI / 2;
const canvas = $('view'), coarse = matchMedia('(pointer:coarse)').matches, VIEW = coarse ? 190 : 250;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: !coarse, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.fog = new THREE.Fog(0xf2a072, 50, VIEW);
const camera = new THREE.PerspectiveCamera(66, 1, .1, 900);
const hemi = new THREE.HemisphereLight(0xffd9c0, 0x7a5a78, .82), sun = new THREE.DirectionalLight(0xffb873, .85); scene.add(hemi, sun, sun.target);
sun.castShadow = true; sun.shadow.mapSize.set(coarse ? 1024 : 2048, coarse ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -38, right: 38, top: 38, bottom: -38, near: 1, far: 170 }); sun.shadow.bias = -.0012; sun.shadow.normalBias = .05;
const SUN = new THREE.Vector3(-.75, .62, -.55).normalize();
const lam = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, ...o });

/* ---- 材質 ---- */
const NOISE = `varying vec3 vWP; float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}\n`;
const PATTERN = {
  road: 'float k=.90+.10*ns(p*14.)+.16*(ns(p*.28)-.4); k*=1.-.16*smoothstep(.985,1.,1.-abs(ns(p*.35+7.)-.5)*2.);',
  brick: 'vec2 b=p*vec2(2.,4.); b.x+=.5*mod(floor(b.y),2.); vec2 f=fract(b); float k=.92+.18*(h2(floor(b))-.4); k*=mix(.74,1.,step(.05,f.x)*step(.08,f.y));',
  tile: 'vec2 f=fract(p*.8); float k=.95+.14*(h2(floor(p*.8))-.5)+.06*ns(p*9.); k*=mix(.78,1.,step(.03,f.x)*step(.03,f.y));',
  dirt: 'float k=.80+.26*ns(p*1.1)+.12*ns(p*7.);', grass: 'float k=.70+.34*ns(p*.8)+.26*ns(p*vec2(11.,9.));',
  wood: 'vec2 b=vec2(p.x*.4,p.y*3.); float r=floor(b.y); float k=.88+.22*(h2(vec2(floor(b.x+r*.37),r))-.4)+.08*ns(vec2(p.x*2.,p.y*30.)); k*=mix(.65,1.,step(.06,fract(b.y)));',
  roof: 'vec2 f=fract(p*.33); float k=.93+.10*ns(p*5.)+.14*(ns(p*.5)-.5); k*=mix(.84,1.,step(.015,f.x)*step(.015,f.y));',
  water: 'float w=ns(p*vec2(.9,.35)+vec2(uT*.5,uT*.2))+ns(p*vec2(1.7,.8)-vec2(uT*.4,uT*.3)); float k=.86+.22*w+.55*smoothstep(1.38,1.5,w);',
};
const uT = { value: 0 }, gmats = {};
function gmat(type, color) {
  const id = type + color; if (gmats[id]) return gmats[id]; const m = lam(color, { side: THREE.DoubleSide }); m.customProgramCacheKey = () => 'g' + type;
  m.onBeforeCompile = s => { s.uniforms.uT = uT; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uT;' + NOISE).replace('#include <color_fragment>', `#include <color_fragment>\n{vec2 p=vWP.xz;${PATTERN[type]} ${type === 'water' ? '' : 'k=mix(k,.93,smoothstep(22.,85.,distance(vWP,cameraPosition)));'} diffuseColor.rgb*=k;}`); };
  return gmats[id] = m;
}
// 部品用: 色の種類(普通・塗り替え・光る)を見分ける
const kitMat = lam(0xffffff, { vertexColors: true });
kitMat.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float flag; varying float vEm;').replace('#include <color_vertex>', 'vColor=color; vEm=step(.2,flag)*step(flag,.75);\n#ifdef USE_INSTANCING_COLOR\nif(flag<.4) vColor*=instanceColor;\n#endif'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vEm;').replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb=mix(gl_FragColor.rgb,vColor*1.06,vEm);\n#include <tonemapping_fragment>'); };
// 箱用: ふちを明るく、下を暗く、表面にむら
const boxMat = lam(0xffffff);
boxMat.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP,vL,vS;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvL=position;\n#ifdef USE_INSTANCING\nvS=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vWP=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;\n#else\nvS=vec3(1.);vWP=position;\n#endif'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vL,vS;' + NOISE).replace('#include <color_fragment>', '#include <color_fragment>\n{vec3 d=(.5-abs(vL))*vS; float a=min(d.x,d.y),b=min(d.y,d.z),c=min(d.x,d.z); float e=max(max(min(a,b),min(b,c)),min(a,c)); e=max(d.x,max(d.y,d.z))<.001?0.:min(max(d.x,d.y),min(max(d.y,d.z),max(d.x,d.z))); float k=.93+.10*ns(vWP.xz*3.+vWP.y*2.3); k*=1.+.16*(1.-smoothstep(.02,.05,e)); k*=mix(.80,1.,smoothstep(0.,.9,(vL.y+.5)*vS.y+.35)); diffuseColor.rgb*=k;}'); };

/* ---- 部品（ブレンダー製） ---- */
const GEO = (() => {
  const g = { box: new THREE.BoxGeometry(1, 1, 1), cyl: new THREE.CylinderGeometry(.5, .5, 1, 12), glow: new THREE.BoxGeometry(1, 1, 1) }, K = window.KIT, raw = atob(K.data), u = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) u[i] = raw.charCodeAt(i); K.data = null;
  for (const k in K.m) {
    const [o, nv, ni, sc] = K.m[k], q = new Int16Array(u.buffer, o, nv * 8), pos = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) for (let a = 0; a < 3; a++) pos[i * 3 + a] = q[i * 8 + a] / sc;
    const ib = new THREE.InterleavedBuffer(new Int8Array(u.buffer, o, nv * 16), 16), cb = new THREE.InterleavedBuffer(new Uint8Array(u.buffer, o, nv * 16), 16), b = new THREE.BufferGeometry();
    b.setAttribute('position', new THREE.BufferAttribute(pos, 3)); b.setAttribute('normal', new THREE.InterleavedBufferAttribute(ib, 3, 8, true)); b.setAttribute('color', new THREE.InterleavedBufferAttribute(cb, 3, 12, true)); b.setAttribute('flag', new THREE.InterleavedBufferAttribute(cb, 1, 15, true));
    b.setIndex(new THREE.BufferAttribute(new Uint16Array(u.buffer, o + nv * 16, ni), 1)); b.computeBoundingSphere(); g[k] = b;
  }
  return g;
})();
const glowMat = new THREE.MeshBasicMaterial(), matOf = k => k === 'box' || k === 'cyl' ? boxMat : k === 'glow' ? glowMat : kitMat;
const CH = 80, chunks = new Map(), groups = new Map(), chunkOf = n => Math.floor(n / CH);
const group = n => { const c = chunkOf(n); if (!groups.has(c)) { const g = new THREE.Group(); groups.set(c, g); scene.add(g); } return groups.get(c); };
const hold = (o, n) => { group(n).add(o); return o; };
// 動かない部品: まとめて描く
function put(kind, x, y, n, rot = 0, s = 1, color = 0xffffff, tilt = 0) { const id = kind + '|' + chunkOf(n); if (!chunks.has(id)) chunks.set(id, []); chunks.get(id).push([x, y, n, rot, Array.isArray(s) ? s : [s, s, s], color, tilt]); }
const SMALL = new Set(['grass', 'bush', 'shrub', 'planter', 'bike', 'vend', 'post', 'cone', 'rail', 'bench', 'mirror', 'stop', 'jizo', 'toro', 'fox', 'rock', 'chochin']), smalls = [], NEAR = coarse ? 75 : 130; // 遠くでは描かない小物
function buildChunks() {
  const o = new THREE.Object3D(), col = new THREE.Color(), v = new THREE.Vector3();
  for (const [id, list] of chunks) {
    const [kind, c] = id.split('|'), src = GEO[kind], g = new THREE.BufferGeometry(); g.index = src.index; g.attributes = { ...src.attributes }; if (!src.boundingSphere) src.computeBoundingSphere();
    const m = new THREE.InstancedMesh(g, matOf(kind), list.length), bb = new THREE.Box3(), r = src.boundingSphere;
    list.forEach(([x, y, n, rot, s, color, tilt], i) => { o.position.set(x, y, -n); o.rotation.set(tilt, rot, 0, 'YXZ'); o.scale.set(...s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, col.set(color)); v.copy(r.center).applyMatrix4(o.matrix); const q = r.radius * Math.max(...s); bb.expandByPoint(v.clone().addScalar(q)); bb.expandByPoint(v.clone().addScalar(-q)); });
    g.boundingSphere = bb.getBoundingSphere(new THREE.Sphere()); m.castShadow = kind !== 'glow' && kind !== 'grass'; m.receiveShadow = kind !== 'glow'; if (SMALL.has(kind)) smalls.push([m, +c]); group((+c + .5) * CH).add(m);
  }
  chunks.clear();
}
// 動く部品: 1つずつ
function prop(kind, color = 0xffffff, s = 1) { const m = new THREE.InstancedMesh(GEO[kind], matOf(kind), 1), o = new THREE.Object3D(); if (!GEO[kind].boundingSphere) GEO[kind].computeBoundingSphere(); if (Array.isArray(s)) o.scale.set(...s); else o.scale.setScalar(s); o.updateMatrix(); m.setMatrixAt(0, o.matrix); m.setColorAt(0, new THREE.Color(color)); m.castShadow = m.receiveShadow = true; const g = new THREE.Group(); g.userData.kind = kind; g.add(m); if (Array.isArray(s)) m.frustumCulled = false; scene.add(g); return g; }

/* ---- 当たり判定つきの箱など ---- */
const solids = [], camSolids = [];
const solid = (x0, x1, n0, n1, y0, y1, o = {}) => { const s = { x0, x1, n0, n1, y0, y1, ...o }; solids.push(s); return s; };
const cam = (x0, x1, n0, n1, y0, y1) => camSolids.push({ x0, x1, n0, n1, y0, y1 });
const deco = (x0, x1, n0, n1, y0, y1, c) => put('box', (x0 + x1) / 2, (y0 + y1) / 2, (n0 + n1) / 2, 0, [x1 - x0, y1 - y0, n1 - n0], c);
const box = (x0, x1, n0, n1, y0, y1, c, o) => { deco(x0, x1, n0, n1, y0, y1, c); return solid(x0, x1, n0, n1, y0, y1, o); };
const glow = (x, y, n, w, h, d, c) => put('glow', x, y, n, 0, [w, h, d], c);
const pole = (x, n, y0, y1, r, c) => put('cyl', x, (y0 + y1) / 2, n, 0, [r * 2, y1 - y0, r * 2], c);
function flat(x0, x1, n0, n1, y, color, type = 'road') { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, n1 - n0), gmat(type, color)); m.rotation.x = -E; m.position.set((x0 + x1) / 2, y, -(n0 + n1) / 2); m.receiveShadow = true; if (n1 - n0 > 400 || x1 - x0 > 500) { m.userData.stay = 1; scene.add(m); } else hold(m, (n0 + n1) / 2); return m; }
function ramp(x0, x1, n0, n1, ya, yb, color, type, o = {}) { // 北へ向かって ya → yb
  const L = n1 - n0, s = solid(x0, x1, n0, n1, Math.min(ya, yb) - 3, Math.max(ya, yb), { ya, yb, ...o }), g = new THREE.PlaneGeometry(x1 - x0, Math.hypot(L, yb - ya)), m = new THREE.Mesh(g, gmat(type, color)); m.rotation.x = -E + Math.atan2(yb - ya, L); m.position.set((x0 + x1) / 2, (ya + yb) / 2, -(n0 + n1) / 2); m.receiveShadow = true; hold(m, (n0 + n1) / 2); return s;
}
const signMats = {};
function textSign(text, x, y, n, w, h, bg, fg, rot = 0, vertical = false, lit = true) {
  const id = [text, w, h, bg, fg, vertical].join(); if (!signMats[id]) {
    const c = document.createElement('canvas'), k = 256 / Math.max(w, h); c.width = Math.round(w * k); c.height = Math.round(h * k); const g = c.getContext('2d'), F = '"M PLUS 1p","Hiragino Sans","Noto Sans CJK JP",sans-serif', chars = [...text]; g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height); g.strokeStyle = fg; g.globalAlpha = .5; g.lineWidth = 3; g.strokeRect(5, 5, c.width - 10, c.height - 10); g.globalAlpha = 1; g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    if (vertical) { const f = Math.min(c.width * .72, c.height * .88 / chars.length); g.font = `800 ${f}px ${F}`; chars.forEach((ch, i) => g.fillText(ch, c.width / 2, c.height / 2 + (i - (chars.length - 1) / 2) * f * 1.03)); } else { g.font = `800 ${Math.min(c.height * .66, c.width * .88 / chars.length)}px ${F}`; g.fillText(text, c.width / 2, c.height / 2); }
    const t = new THREE.CanvasTexture(c); t.anisotropy = 4; signMats[id] = lit ? new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide }) : lam(0xffffff, { map: t, side: THREE.DoubleSide });
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), signMats[id]); m.position.set(x, y, -n); m.rotation.y = rot; return hold(m, n);
}
// 地面の明かり（夜に濃くなる）
const poolMat = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.5, 'rgba(255,255,255,.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0, color: 0xffb060, fog: false }); })(), poolGeo = new THREE.PlaneGeometry(1, 1).rotateX(-E);
const pool = (x, y, n, r = 5) => { const m = new THREE.Mesh(poolGeo, poolMat); m.scale.set(r * 2, 1, r * 2); m.position.set(x, y + .04, -n); m.renderOrder = 2; hold(m, n); };
const lamp = (x, n, rot = 0, y = 0) => { put('lamp', x, y, n, rot); pool(x + Math.sin(rot), y, n - Math.cos(rot) * 1, 5.5); };

/* ---- 空と時間帯 ---- */
const sky = new THREE.Group(); scene.add(sky); const tinted = [], C = h => new THREE.Color(h);
const domeU = { a: { value: C(0) }, b: { value: C(0) }, c: { value: C(0) }, d: { value: C(0) }, night: { value: 0 } };
let discSun, haloSun, moon;
{
  const dome = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: domeU, vertexShader: 'varying vec3 v; void main(){v=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 v; uniform vec3 a,b,c,d; uniform float night; float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} void main(){float y=v.y; vec3 k=y<.06?mix(d,c,smoothstep(-.02,.06,y)):y<.3?mix(c,b,smoothstep(.06,.3,y)):mix(b,a,smoothstep(.3,.8,y)); vec2 q=vec2(atan(v.x,v.z)*60.,y*90.); vec2 i=floor(q); float s=step(.955,h(i))*smoothstep(.45,.0,length(fract(q)-.5)*(1.+2.*h(i+3.))); gl_FragColor=vec4(k+s*night*smoothstep(.05,.3,y),1.);}' })); dome.renderOrder = -5; sky.add(dome);
  const basic = o => new THREE.MeshBasicMaterial({ fog: false, depthWrite: false, ...o }), at = (m, az, y, r) => { m.position.set(Math.sin(az) * r, y, -Math.cos(az) * r); m.rotation.y = -az; m.renderOrder = -3; sky.add(m); return m; };
  haloSun = at(new THREE.Mesh(new THREE.CircleGeometry(64, 40), basic({ color: 0xffc77a, transparent: true, opacity: .35 })), -.42, 120, 640); haloSun.renderOrder = -4; discSun = at(new THREE.Mesh(new THREE.CircleGeometry(44, 40), basic({ color: 0xfff0b0, transparent: true })), -.42, 120, 630);
  moon = at(new THREE.Mesh(new THREE.CircleGeometry(26, 40), basic({ color: 0xfff6dc, transparent: true, opacity: 0 })), .32, 250, 620);
  const add = (m, day, night) => { tinted.push([m.material, C(day), C(night)]); return m; }, M = (g, o = {}) => new THREE.Mesh(g, basic({ side: THREE.DoubleSide, ...o }));
  const ridge = (r, base, amp, day, night, sd) => { const s = new THREE.Shape(); s.moveTo(-1100, -60); for (let x = -1100; x <= 1100; x += 30) s.lineTo(x, base + amp * (Math.sin(x * .011 + sd) + .6 * Math.sin(x * .027 + sd * 2) + .25 * Math.sin(x * .09))); s.lineTo(1100, -60); for (const az of [0, E, -E, Math.PI]) add(at(M(new THREE.ShapeGeometry(s)), az, 0, r), day, night).renderOrder = -2; };
  const shp = p => { const f = new THREE.Shape(); p.forEach((q, i) => i ? f.lineTo(...q) : f.moveTo(...q)); return new THREE.ShapeGeometry(f); };
  add(at(M(shp([[-190, -20], [-110, 40], [-60, 82], [-30, 122], [30, 122], [60, 82], [110, 40], [190, -20]])), .5, 0, 620), 0x9a5c86, 0x232a55); add(at(M(shp([[-52, 92], [-30, 122], [30, 122], [52, 92], [30, 98], [14, 88], [-6, 99], [-26, 87]])), .5, 0, 618), 0xffd9c4, 0x8a94c8);
  ridge(585, 34, 15, 0xc9738a, 0x1c2450, 2.2); ridge(560, 20, 11, 0xa9587a, 0x141a3e, 1);
  for (const [az, y, w] of [[-.9, 190, 170], [.1, 235, 210], [.95, 175, 150], [1.7, 220, 190], [-1.8, 200, 160], [2.7, 210, 200]]) for (let i = 0; i < 5; i++) { const m = add(at(M(new THREE.CircleGeometry(1, 22), { transparent: true, opacity: .7 }), az + i * .055, y + (i % 3) * 8, 600), i % 2 ? 0xffb38a : 0xf48f7c, i % 2 ? 0x34407a : 0x2a3468); m.scale.set(w * (.30 + .1 * (i % 3)), 8 + 4 * (i % 2), 1); }
}
const TIMES = [ // [進んだ距離n, 上, 中, 下, 地平(霧), 空の光, 地面の光, 強さ, 太陽, 強さ, 夜]
  [0, 0x4b3a7c, 0xc0627e, 0xff9e68, 0xf2a072, 0xffd9c0, 0x8a6a84, .98, 0xffb873, .80, 0], [600, 0x43306f, 0xb0506f, 0xff8450, 0xea865e, 0xffcfb8, 0x83627f, .96, 0xffa05c, .80, .05],
  [1000, 0x2c2660, 0x7a4486, 0xf07a68, 0xc7687a, 0xe8c0d0, 0x5f4a78, .84, 0xff8c6a, .62, .35], [1350, 0x191d50, 0x413c86, 0xa85c90, 0x72508c, 0xc2b4ee, 0x514a80, .90, 0xc89ae0, .42, .75], [1750, 0x0c1238, 0x1c2a66, 0x3e4c8c, 0x33407c, 0xaab8ff, 0x4a4880, .92, 0xa8baff, .42, 1], [2300, 0x0a0f30, 0x18245c, 0x34437f, 0x2c386e, 0xaab8ff, 0x4a4880, .92, 0xa8baff, .42, 1],
].map(k => k.map((v, i) => [1, 2, 3, 4, 5, 6, 8].includes(i) ? C(v) : v));
function timeOfDay(n) {
  let i = 0; while (i < TIMES.length - 2 && n > TIMES[i + 1][0]) i++; const a = TIMES[i], b = TIMES[i + 1], f = clamp((n - a[0]) / (b[0] - a[0]), 0, 1), L = (o, j) => o.copy(a[j]).lerp(b[j], f), N = j => a[j] + (b[j] - a[j]) * f, night = N(10);
  L(domeU.a.value, 1); L(domeU.b.value, 2); L(domeU.c.value, 3); L(domeU.d.value, 4); L(scene.fog.color, 4); L(hemi.color, 5); L(hemi.groundColor, 6); hemi.intensity = N(7); L(sun.color, 8); sun.intensity = N(9); domeU.night.value = night; poolMat.opacity = .12 + night * .42;
  for (const [m, d, k] of tinted) m.color.copy(d).lerp(k, night); const y = 120 - night * 190; discSun.position.y = haloSun.position.y = y; discSun.material.opacity = clamp(1.3 - night * 1.4, 0, 1); haloSun.material.opacity = .35 * discSun.material.opacity; moon.material.opacity = clamp(night * 2 - 1, 0, 1); return night;
}
