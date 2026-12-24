'use strict';
/* ============ 人物 ============
   形は people.js（models/build_people.py がブレンダーで作る）。骨は休めの姿勢で回転なし、前は -z */
const people = (() => {
  const D = window.PEOPLE, raw = atob(D.data), u8 = new Uint8Array(raw.length); for (let i = 0; i < raw.length; i++) u8[i] = raw.charCodeAt(i); D.data = null;
  const buf = u8.buffer, geos = {};
  for (const k in D.models) {
    const [o, nv, ni] = D.models[k], p = new Int16Array(buf, o, nv * 4), pos = new Float32Array(nv * 3); for (let i = 0; i < nv; i++) for (let a = 0; a < 3; a++) pos[i * 3 + a] = p[i * 4 + a] / 8000;
    const g = new THREE.BufferGeometry(), at = (n, A, off, norm) => g.setAttribute(n, new THREE.BufferAttribute(new A(buf, o + nv * off, nv * 4), 4, norm));
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); at('normal', Int8Array, 8, true); at('color', Uint8Array, 12, true); at('skinIndex', Uint8Array, 16, false); at('skinWeight', Uint8Array, 20, true);
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf, o + nv * 24, ni), 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 1.9); geos[k] = g;
  }
  return { bones: D.bones, geos };
})();
const toonRamp = new THREE.DataTexture(new Uint8Array([105, 105, 205, 255]), 4, 1, THREE.LuminanceFormat); toonRamp.minFilter = toonRamp.magFilter = THREE.NearestFilter; // 影の境目がくっきりした塗り
 toonRamp.needsUpdate = true;
const MAT = {
  body: new THREE.MeshToonMaterial({ vertexColors: true, skinning: true, gradientMap: toonRamp }),
  line: new THREE.MeshBasicMaterial({ color: 0x2a1626, skinning: true, side: THREE.BackSide }),
  ghost: new THREE.MeshBasicMaterial({ color: 0xbfe9ff, skinning: true, transparent: true, opacity: .34 }),
};
// 夕日の縁取り光
MAT.body.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <tonemapping_fragment>', 'float rim = 1. - max(dot(normalize(vViewPosition), normal), 0.); gl_FragColor.rgb += vec3(1., .62, .34) * smoothstep(.60, .66, rim) * .26 * clamp(normal.y * .6 + .55, 0., 1.);\n#include <tonemapping_fragment>'); };
MAT.line.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += normalize(normal) * .0042;'); };
function person(model, { ghost = false, s = 1, carry = '', stoop = 0 } = {}) {
  const g = new THREE.Group(), body = new THREE.Group(), geo = people.geos[model], b = {}, list = people.bones.map(([n, p, x, y, z], i) => { const o = new THREE.Bone(); o.name = n; o.position.set(x, y, z); b[n] = o; o.userData.p = p; return o; });
  g.add(body); list.forEach(o => (o.userData.p < 0 ? body : list[o.userData.p]).add(o)); body.updateMatrixWorld(true);
  const skel = new THREE.Skeleton(list), mk = m => { const o = new THREE.SkinnedMesh(geo, m); body.add(o); o.bind(skel, new THREE.Matrix4()); return o; };
  const mesh = mk(ghost ? MAT.ghost : MAT.body), line = ghost ? null : mk(MAT.line); mesh.castShadow = !ghost; mesh.receiveShadow = false;
  g.scale.setScalar(s); scene.add(g);
  return { g, body, b, mesh, line, carry, stoop, near: geo, far: people.geos[model + '_far'], land: 0, blink: 1 + Math.random() * 3, ph: 0, st: '', since: 0, hipY: b.hips.position.y };
}
const detail = (c, near) => { const g = near ? c.near : c.far; if (c.mesh.geometry !== g) { c.mesh.geometry = g; if (c.line) c.line.geometry = g; } };
const up0 = v => Math.max(0, v);
function pose(c, speed, dt, st = 'run', time = 0) {
  c.ph += speed * dt * (speed > 4 ? 1.15 : 1.9); if (c.st !== st) { if (c.st === 'air' && st === 'run') c.land = 1; c.st = st; c.since = 0; } c.since += dt;
  const k = clamp(speed / 10, 0, 1.2), w = clamp(speed / 1.5, 0, 1), jog = clamp((speed - 3) / 5, 0, 1), s = Math.sin(c.ph), q = Math.cos(c.ph), t = {}, B = c.body; let lean = 0, by = 0, bz = 0, hip = 0;
  const set = (n, x, y = 0, z = 0) => { t[n] = [x, y, z]; };
  if (st === 'slide') { // 足から滑りこむ
    lean = .92; by = -.37; bz = -.42; hip = -.02;
    set('hips', .1, .25, 0); set('spine', -.18, -.1); set('chest', -.22, -.15); set('neck', -.25); set('head', -.35, -.05);
    set('thighL', .62, 0, -.06); set('shinL', -.12); set('footL', .25); set('thighR', 1.25, 0, .22); set('shinR', -1.9); set('footR', -.1);
    set('armL', -1.0, 0, -.55); set('foreL', .35); set('armR', .9, 0, .75); set('foreR', 1.0);
  } else if (st === 'air') { // 大またの跳躍
    const f = clamp((c.since - .25) * 2.2, 0, 1); lean = -.14;
    set('hips', -.05, .18); set('spine', -.08, -.15); set('chest', -.06 - .1 * f, -.2); set('head', .12);
    set('thighL', 1.35 - .55 * f, 0, -.04); set('shinL', -1.45 + .85 * f); set('footL', .1); set('thighR', -.62 + .5 * f, 0, .04); set('shinR', -.95 + .3 * f); set('footR', -.55 + .4 * f);
    set('armL', -.9, 0, -.45 - .5 * f); set('foreL', .9 - .4 * f); set('armR', 1.9 - .8 * f, 0, .35 + .6 * f); set('foreR', .8 - .3 * f);
  } else if (st === 'fall') { // しりもち
    lean = .35; hip = -.76; bz = .25; const j = Math.sin(time * 14) * .06;
    set('spine', -.35); set('chest', -.25, j); set('head', -.1, j * 2, j * 2); set('thighL', 1.28, 0, -.28); set('shinL', -.12); set('footL', .15); set('thighR', 1.95, 0, .3); set('shinR', -1.55); set('footR', .1);
    set('armL', -.75, 0, -.35); set('foreL', .1); set('armR', 1.5, 0, -.25); set('foreR', 1.7);
  } else if (st === 'sit') { // トロッコ
    hip = -.42; const j = Math.sin(time * 9) * .05; set('spine', -.1); set('chest', -.05, j); set('head', .1, j); for (const n of 'LR') { const q = n === 'L' ? -1 : 1; set('thigh' + n, 1.45, 0, q * .1); set('shin' + n, -1.3); set('arm' + n, 2.6 + j * 3, 0, -q * .35); set('fore' + n, .3); }
  } else if (st === 'hang') { // 滑車
    lean = .12; const j = Math.sin(time * 5) * .12; set('spine', .05); set('head', .1); for (const n of 'LR') { const q = n === 'L' ? -1 : 1; set('arm' + n, 2.95, 0, -q * .12); set('fore' + n, .15); set('thigh' + n, .55 + j * q); set('shin' + n, -.7); set('foot' + n, -.3); }
  } else if (st === 'cheer') {
    const h = Math.abs(Math.sin(time * 5.5)), l = 1 - h; by = h * .24; hip = -.05 * l;
    set('spine', .06); set('chest', .1); set('head', .18, Math.sin(time * 2.7) * .12, Math.sin(time * 5.5) * .08); set('armL', 2.75, 0, .28 - .2 * h); set('armR', 2.75, 0, -.28 + .2 * h); set('foreL', .25 + .3 * l); set('foreR', .25 + .3 * l);
    for (const n of 'LR') { set('thigh' + n, .32 * l + .1, 0, n === 'L' ? -.07 : .07); set('shin' + n, -.6 * l - (n === 'L' ? .9 : .2) * h); set('foot' + n, .3 * l - .5 * h); }
  } else {
    const br = Math.sin(time * 1.9), idle = 1 - w, S = (.42 + .5 * jog) * (.75 + .25 * k) * w; lean = -.17 * jog * k;
    hip = w * ((.055 * jog + .012) * Math.cos(2 * c.ph + .7) - .045 * jog - .012) - .004 * idle;
    set('hips', -.05 * jog, .16 * s * w, .045 * q * w + .025 * idle); set('spine', -.06 * jog - c.stoop, -.14 * s * w, -.03 * q * w - .02 * idle); set('chest', -.05 * jog - c.stoop * .8 + br * .014, -.22 * s * w * (.4 + .6 * jog), -.03 * q * w);
    set('neck', c.stoop * .7); set('head', .16 * jog + c.stoop * .6, .20 * s * w * (.3 + .7 * jog) + Math.sin(time * .5) * .16 * idle, -.02 * idle);
    for (const [n, d] of [['L', 1], ['R', -1]]) {
      const a = d * s, v = d * q; // a: 前後, v: 前へ振り出し中
      set('thigh' + n, a * S + .2 * jog * w + (n === 'L' ? .0 : .05) * idle, 0, -d * .035 * idle);
      set('shin' + n, -(.07 + (.62 + 1.15 * jog) * Math.pow(up0(Math.cos(c.ph + (d > 0 ? .35 : .35 + Math.PI))), 1.3) + .24 * jog * up0(-v)) * w - (n === 'L' ? .02 : .10) * idle);
      set('foot' + n, (.22 * up0(a) * (v < 0 ? 1 : .4) - .62 * up0(-a) * (.5 + .5 * jog)) * w + (n === 'L' ? .02 : .05) * idle);
      const hold = c.carry === n ? .25 : 1;
      set('arm' + n, -a * (.45 + .55 * jog) * w * hold + br * .015, -d * .12 * jog, d * (.10 * jog - .04 * idle)); set('fore' + n, (hold < 1 ? .1 : .22 + 1.35 * jog - a * .28 * jog) * w + .16 * idle, d * -.35 * jog); set('hand' + n, .1, 0, 0);
    }
  }
  // 着地でひざを沈める・まばたき
  c.land = Math.max(0, c.land - dt * 5.5); if (st === 'run' && c.land) { const d = Math.sin(c.land * Math.PI) * .9; hip -= .10 * d; for (const n of 'LR') { t['thigh' + n][0] += .42 * d; t['shin' + n][0] -= .85 * d; t['foot' + n][0] += .4 * d; } t.spine[0] -= .16 * d; }
  c.blink -= dt; if (c.blink < -.13) c.blink = 1.4 + Math.random() * 3.6; const lid = st === 'fall' ? .12 : c.blink < 0 ? clamp(Math.abs(c.blink + .065) / .065, .1, 1) : 1; c.b.eyeL.scale.y = c.b.eyeR.scale.y = lid;
  const e = 1 - Math.exp(-(st === 'run' && c.since > .22 ? 55 : 17) * dt); B.rotation.x += (lean - B.rotation.x) * e; B.position.y += (by - B.position.y) * e; B.position.z += (bz - B.position.z) * e;
  c.b.hips.position.y += (c.hipY + hip - c.b.hips.position.y) * e;
  for (const n in c.b) { if (/tail|pony|bag|eye/.test(n)) continue; const r = c.b[n].rotation, v = t[n] || [0, 0, 0]; r.x += (v[0] - r.x) * e; r.y += (v[1] - r.y) * e; r.z += (v[2] - r.z) * e; }
  // 揺れもの
  const bump = Math.sin(2 * c.ph + .4) * w; c.b.bag.rotation.x = -.05 * up0(bump) * (1 + jog) - .02; c.b.bag.rotation.z = .035 * s * w;
  const wind = clamp(speed / 9, 0, 1.15); for (let i = 0; i < 5; i++) { const r = c.b['tail' + i].rotation, flap = Math.sin(time * 12 - i * 1.15) * (.05 + .2 * wind) * (i ? 1 : .4); r.x = (i === 0 ? .12 : i === 1 ? 1.15 : .1) * (1 - Math.min(1, wind)) + (i ? .07 : .25) * wind - lean * (i ? 0 : 1) + flap; r.y = Math.sin(time * 8.3 - i * .9) * .10 * wind; }
  c.b.pony0.rotation.x = -.25 * jog + bump * .10; c.b.pony1.rotation.x = -.15 * jog + bump * .14; c.b.pony0.rotation.z = s * .12 * w;
}
