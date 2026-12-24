'use strict';
/* 帰宅RTA 本体: 動き・記録・表示・操作。仕掛けはすべて計測時刻 T だけで動くので、毎回同じ動きになる */
const hero = person('hero'), ghost = person('hero', { ghost: true });
ghost.g.visible = false; detail(ghost, false);
const WALKERS = [['woman', .95, 'R'], ['salaryman', 1.03, 'L'], ['granny', .88, 'R', .2], ['girl', .92, 'R'], ['uncle', .98, '', .06]];
let wi = 0; const MOB = MOBS.map(m => { if (m.teacher) return { ...m, c: person('teacher', { s: 1.1 }) }; const [k, s, carry, stoop = 0] = WALKERS[wi++ % 5]; return { ...m, c: person(k, { s, carry, stoop }) }; });
const mobPos = (m, t) => { const a = t * m.w + m.p; return [m.x + (m.ax || 0) * Math.sin(a), m.n + (m.an || 0) * Math.sin(a), (m.ax || 0) * Math.cos(a), (m.an || 0) * Math.cos(a)]; };
const CAR = CARS.map(([n, d, v, p, c, kind = 'car', kart]) => { const g = prop(kind, c); g.rotation.y = d > 0 ? E : -E; if (kart) g.scale.y = .62; return { n, d, v, p, g, h: kart ? 1.15 : 1.5 }; });
const carX = (c, t) => { const u = mod(c.v * t + c.p, 300); return c.d > 0 ? -20 + u : 280 - u; };
const CAN = CANS.map(([x, y, n]) => {
  const g = new THREE.Group(), m = new THREE.Mesh(new THREE.CylinderGeometry(.24, .24, .7, 14), lam(0x31c4d6, { emissive: 0x126a78 })), b = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, .22, 14), new THREE.MeshBasicMaterial({ color: 0xffd23f })), h = new THREE.Mesh(new THREE.TorusGeometry(.6, .04, 6, 24), new THREE.MeshBasicMaterial({ color: 0xfff6e8 })); g.add(m, b, h); g.position.set(x, y, -n); scene.add(g); return { x, y, n, g, got: false };
});
const cart = prop('cart'), dogG = prop('dog', 0xffffff, 1.15), legs = [[-.1, -.28], [.1, -.28], [-.1, .28], [.1, .28]].map(([x, y]) => { const l = prop('leg'); l.position.set(x * 1.15, .48, -y * 1.15); dogG.add(l); return l; });
// 土けむり
const puffs = [...Array(26)].map(() => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(.2, 0), new THREE.MeshBasicMaterial({ color: 0xffe9cf, transparent: true })); m.visible = false; scene.add(m); return { m, t: 0, vx: 0, vz: 0 }; }); let pi = 0;
function puff(k = 1) { for (let i = 0; i < k; i++) { const p = puffs[pi++ % puffs.length]; p.t = .5; p.m.visible = true; p.m.position.set(P.x + (Math.random() - .5) * .5, P.y + .1, -P.n + (Math.random() - .5) * .5); p.vx = (Math.random() - .5) * 2; p.vz = (Math.random() - .5) * 2; } }


// 夜空の花火
const BURSTS = [...Array(6)].map((_, i) => {
  const N = 90, g = new THREE.BufferGeometry(), d = [], p = new Float32Array(N * 3); for (let k = 0; k < N; k++) { const y = 1 - 2 * (k + .5) / N, a = k * 2.4, r = Math.sqrt(1 - y * y), s = k % 3 ? 1 : .55; d.push(Math.cos(a) * r * s, y * s, Math.sin(a) * r * s); }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 3.4, transparent: true, fog: false, depthWrite: false, blending: THREE.AdditiveBlending, color: [0xffc04a, 0xff6a7a, 0x7ad8ff, 0xb0ff8a, 0xffa0f0, 0xfff0c0][i] })); m.frustumCulled = false; m.userData.stay = 1; scene.add(m); return { m, d, p, i, k: -1 };
});
function fireworks(t, on) {
  for (const b of BURSTS) { b.m.visible = on; if (!on) continue; const per = 3.6, q = t / per + b.i / 6, k = Math.floor(q), u = (q - k) * per; const a = Math.sin(k * 7.3 + b.i * 3.1) * .75, r = 170 + 50 * Math.cos(k * 3 + b.i); if (k !== b.k) { b.k = k; if (state === 'run') SND.pop(.1); b.x = camera.position.x + Math.sin(a) * r; b.z = camera.position.z - Math.cos(a) * r; b.y = 75 + 35 * Math.sin(k * 5 + b.i * 2); }
    const s = 34 * (1 - Math.exp(-u * 2.6)), f = u * u * 2.2; for (let i = 0; i < b.p.length; i += 3) { b.p[i] = b.x + b.d[i] * s; b.p[i + 1] = b.y + b.d[i + 1] * s - f; b.p[i + 2] = b.z + b.d[i + 2] * s; } b.m.geometry.attributes.position.needsUpdate = true; b.m.material.opacity = clamp(1.5 - u * .6, 0, 1); }
}

/* ============ 音 ============ */
let ac = null, master = null, muted = false, bgm = 0, beat = 0;
function audioOn() { try { if (!ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); master = ac.createGain(); master.gain.value = muted ? 0 : .5; master.connect(ac.destination); } ac.resume(); } catch (e) { ac = null; } }
function tone(f, len, type = 'square', vol = .12, at = 0, to = f) { if (!ac) return; const t = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(to, t + len); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0008, t + len); o.connect(g).connect(master); o.start(t); o.stop(t + len); }
function noise(len, vol, freq, at = 0) { if (!ac) return; const b = ac.createBuffer(1, ac.sampleRate * len, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length); const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq; g.gain.value = vol; s.connect(f).connect(g).connect(master); s.start(ac.currentTime + at); }
const SND = { jump: () => tone(300, .16, 'triangle', .22, 0, 620), slide: () => noise(.4, .4, 900), step: () => noise(.05, .16, 420), land: () => noise(.1, .3, 260), can: () => [784, 988, 1319].forEach((f, i) => tone(f, .14, 'square', .08, i * .06)), hit: () => { tone(190, .3, 'sawtooth', .18, 0, 70); noise(.2, .4, 300); }, splash: () => noise(.7, .6, 700), split: () => [660, 880].forEach((f, i) => tone(f, .18, 'triangle', .18, i * .09)), bell: () => tone(1050, .22, 'triangle', .1), goal: () => [523, 659, 784, 1047, 784, 1047].forEach((f, i) => tone(f, .32, 'triangle', .22, i * .12)), spring: () => tone(220, .3, 'triangle', .25, 0, 880), dash: () => { tone(500, .25, 'sawtooth', .08, 0, 1500); noise(.3, .3, 1800); }, boom: () => { noise(.9, .9, 160); tone(120, .6, 'sine', .4, 0, 40); }, pop: v => { noise(.5, v, 500); noise(.6, v * .5, 3500, .15); }, bark: () => { tone(420, .09, 'sawtooth', .13, 0, 250); tone(460, .1, 'sawtooth', .13, .16, 260); }, crack: () => noise(.25, .4, 700), chime: () => [659, 523, 587, 392].forEach((f, i) => tone(f, 1, 'sine', .22, i * .45)) };
// 区間ごとに曲調が変わる
const CHORDS = [[[220, 262, 330], [175, 220, 262], [262, 330, 392], [196, 247, 294]], [[262, 330, 392], [220, 262, 330], [175, 220, 262], [196, 247, 294]], [[147, 175, 220], [175, 220, 262], [131, 165, 196], [110, 131, 165]], [[294, 330, 440], [262, 330, 392], [220, 294, 330], [262, 294, 392]]], TUNE = [0, 1, 0, 1, 2, 3, 2, 1, 2, 3, 0, 3, 1], TEMPO = [.092, .088, .09, .088, .086, .098, .09, .082, .086, .09, .082, .086, .076];
const LEAD = [[0, , 2, , 1, , 2, 2, , 1, , 0, , 2, 1, ,], [2, , 1, 2, , 0, , 1, 2, , 2, , 1, , 0, ,], [0, , , 1, , , 2, , 0, , , 2, , 1, , ,], [2, 2, , 1, , 0, 1, , 2, , 1, , 0, , 1, ,]];
function music() {
  if (!ac || state !== 'run') { bgm = 0; return; } if (bgm < ac.currentTime) bgm = ac.currentTime + .05; const z = zone(), u = TUNE[z];
  while (bgm < ac.currentTime + .25) { const at = bgm - ac.currentTime, i = beat++ % 64, ch = CHORDS[u][i >> 4]; if (i % 4 === 0) tone(ch[0] / 2, .2, 'triangle', .2, at); if (i % 4 === 2) noise(.04, .13, 5000, at); if (u === 3 && (i % 8 === 0 || i % 8 === 3 || i % 8 === 6)) tone(95, .16, 'sine', .3, at, 55); tone(ch[[0, 1, 2, 1][i % 4]] * 2, .1, 'square', .022, at); const m = LEAD[u][i % 16]; if (m !== undefined) tone(ch[m] * 2, .2, 'triangle', .075, at); bgm += TEMPO[z]; }
}


/* ============ 状態と記録 ============ */
const KEY = 'kitaku-rta-2', NZ = ZONES.length; let rec = null, zbest = {};
try { rec = JSON.parse(localStorage.getItem(KEY)); if (!rec || !(rec.time > 0) || !Array.isArray(rec.splits) || rec.splits.length !== NZ || !Array.isArray(rec.path)) rec = null; zbest = JSON.parse(localStorage.getItem(KEY + 'z')) || {}; } catch (e) { rec = null; }
const fmt = t => { const m = Math.floor(t / 60), s = (t % 60).toFixed(2); return m ? `${m}:${s.padStart(5, '0')}` : s; };
const cut = t => Math.floor(t * 100 + 1e-6) / 100, diff = d => (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2);
const RANKS = [[300, '帰宅神'], [330, '帰宅部のエース'], [380, '帰宅部の正部員'], [480, '見習い帰宅部'], [1e9, '寄り道の常習犯']];
let state = 'title', T = 0, count = 0, splits = [], path = [], yaw = 0, pitch = .3, look = 0, shake = 0, prevRec = null, practice = -1, falls = 0, cans = 0;
let sim = false; const P = {}, input = { x: 0, y: 0, jump: 0, slide: 0 }, dog = {};
const zone = () => Math.min(NZ - 1, practice >= 0 ? practice : splits.length);
function reset() {
  const [x, y, n, f] = practice >= 0 ? ZONES[practice][2] : ZONES[0][2];
  Object.assign(P, { x, n, y, vx: 0, vn: 0, vy: 0, ground: true, air: 0, slideT: 0, slideCd: 0, boost: 0, stun: 0, fall: 0, grace: 0, face: f, vis: y, safe: [x, y, n], step: 0, ride: null, on: null, chute: false, padT: 0 });
  T = 0; splits = []; path = []; falls = cans = 0; yaw = f; pitch = .3; look = 0; input.jump = input.slide = 0; CAN.forEach(c => { c.got = false; c.g.visible = true; }); camD = 5.6;
  Object.assign(dog, { on: false, done: false, trail: [], len: 0, d: 0, i: 0, x: 146, n: 1962, face: -2, rest: 0 }); for (const d of dyns) { d.t = 0; d.gone = 0; moveDyn(d, 0); } drawSplits();
}

/* ============ 動き ============ */
const RAD = .34, H = 1.65, HS = .8, BK = 16;
const bucket = list => { const m = new Map(); for (const s of list) for (let k = Math.floor((s.n0 - 1) / BK); k <= Math.floor((s.n1 + 1) / BK); k++) { if (!m.has(k)) m.set(k, []); m.get(k).push(s); } return n => m.get(Math.floor(n / BK)) || []; };
const near = bucket(solids), nearCam = bucket(camSolids);
let live = []; // 近くの動く足場
function moveDyn(d, t) { const [x, y, n] = d.off(t), b = d.bx, ox = d.x0, oy = d.y1, on = d.n0; d.x0 = b[0] + x; d.x1 = b[1] + x; d.n0 = b[2] + n; d.n1 = b[3] + n; d.y0 = b[4] + y; d.y1 = b[5] + y; d.dx = d.x0 - ox; d.dy = d.y1 - oy; d.dn = d.n0 - on; if (Math.abs(d.dn) > 1 || Math.abs(d.dx) > 1 || Math.abs(d.dy) > 1) d.dx = d.dy = d.dn = 0; }
const over = (s, x, n) => x + RAD > s.x0 && x - RAD < s.x1 && n + RAD > s.n0 && n - RAD < s.n1 && !(s.gone > 0) && (!s.disc || Math.hypot(x - s.cx, n - s.cn) < s.disc + RAD);
const topOf = (s, n) => s.ya === undefined ? s.y1 : s.ya + (s.yb - s.ya) * clamp((n - s.n0) / (s.n1 - s.n0), 0, 1);
function blocked(x, n, y, h, skip) { for (const L of [near(n), live]) for (const s of L) if (s !== skip && over(s, x, n) && y < topOf(s, n) - .001 && y + h > s.y0) return s; return null; }
const free = (x, n) => canStand(x - RAD, n - RAD) && canStand(x + RAD, n - RAD) && canStand(x - RAD, n + RAD) && canStand(x + RAD, n + RAD);
const inVoid = (x, n, m = .1) => VOIDS.find(v => x - m > v[0] && x + m < v[1] && n - m > v[2] && n + m < v[3] && !(v[6] && x > v[6][0] && x < v[6][1]));
let supS = null; function support(x, n, y) { let b = inVoid(x, n) ? -99 : 0; supS = null; for (const L of [near(n), live]) for (const s of L) { const q = topOf(s, n); if (q <= y + .02 && q >= b && over(s, x, n)) { b = q; supS = s; } } return b; }
function stumble(t, msg, back) { P.stun = t; P.fall = t; P.vx = back[0]; P.vn = back[1]; P.slideT = 0; P.boost = 0; P.grace = t + 1.2; shake = .35; falls++; SND.hit(); toast(msg); }
function bounce(s) { P.y = s.y1; P.vy = s.spring; P.ground = false; P.air = 1; P.slideT = 0; s.hit = 1; SND.spring(); puff(4); }
function slideAxis(ax, d) {
  if (!d) return; const h = P.slideT > 0 ? HS : H, x = P.x + (ax === 'x' ? d : 0), n = P.n + (ax === 'n' ? d : 0), v = ax === 'x' ? 'vx' : 'vn';
  if (!free(x, n)) { P[v] = 0; return; }
  if (ax === 'n' && P.y < 3 && x > 127 && P.n < 240 && P.n > 210 && trainClock(T) < TRAIN.shut) for (const [a, dir] of [[220.6, 1], [233.4, -1]]) if ((P.n - a) * dir <= 0 && (n - a) * dir > 0) { P.vn = 0; if (!P.told) { P.told = true; toast('踏切が開くのを待て'); } return; }
  const s = blocked(x, n, P.y, h);
  if (s) {
    const q = topOf(s, n); if (s.spring && P.vy <= 0 && q - P.y < 1.3) { P.x = x; P.n = n; return bounce(s); }
    if (q - P.y <= .56 && (P.ground || P.vy < 0) && !blocked(x, n, q, h, s)) { P.y = q; P.vy = 0; P.ground = true; }
    else { P[v] = 0; return; }
  }
  P.x = x; P.n = n;
}
function respawn(msg) { const [x, y, n] = P.safe; Object.assign(P, { x, n, y, vx: 0, vn: 0, vy: 0, ground: true, on: null, stun: .9, grace: 2, boost: 0, slideT: 0, ride: null }); falls++; toast(msg); shake = .2; }
const V3 = new THREE.Vector3(), TG = new THREE.Vector3();
function startRide(r) { P.ride = { r, s: 0, wait: r.wait || 0 }; P.slideT = 0; P.stun = P.fall = 0; if (!r.wait) { toast(r.word); SND.dash(); } else toast('発射よーい…'); }
function stepRide(dt) {
  const q = P.ride, r = q.r; if (q.wait > 0) { q.wait -= dt; P.x += (r.start[0] - P.x) * dt * 8; P.n += (r.start[2] - P.n) * dt * 8; P.y += (r.start[1] - P.y) * dt * 8; P.vx = P.vn = 0; shake = .08; if (q.wait <= 0) { toast(r.word); SND.boom(); shake = .5; } return; }
  const u0 = q.s / r.len, v = r.v0 + (r.v1 - r.v0) * Math.min(1, u0 * 1.6); q.s += v * dt; const u = Math.min(1, q.s / r.len); r.c.getPointAt(u, V3); r.c.getTangentAt(u, TG);
  P.x = V3.x; P.y = V3.y; P.n = -V3.z; const h = Math.hypot(TG.x, TG.z) || 1, w = Math.min(v, 15); P.vx = TG.x / h * w; P.vn = -TG.z / h * w; P.vy = 0; P.face += wrap(Math.atan2(P.vx, P.vn) - P.face) * Math.min(1, dt * 9); P.ground = false; P.air = 1; if (r.kind !== 'cart' && Math.random() < .3) puff(1);
  if (u >= 1) { P.ride = null; P.grace = .5; SND.land(); shake = .15; puff(8); P.safe = [P.x, Math.max(0, P.y), P.n]; }
}
function stepDog(dt) {
  if (dog.done) return; const D = dog;
  if (!D.on) { if (P.n > 1968 && P.n < 2100 && !P.ride && P.y < 3) { D.on = true; D.trail = [[D.x = 130, D.n = 1954, 0]]; D.len = 0; D.d = 0; D.i = 0; SND.bark(); toast('ワン！ 犬が追ってくる！'); } else return; }
  const L = D.trail[D.trail.length - 1], g = Math.hypot(P.x - L[0], P.n - L[1]); if (g > .3) { D.len += g; D.trail.push([P.x, P.n, D.len]); }
  if (D.rest > 0) { D.rest -= dt; return; } D.d = Math.min(D.len, D.d + 10.4 * dt); while (D.i < D.trail.length - 2 && D.trail[D.i + 1][2] < D.d) D.i++;
  const a = D.trail[D.i], b = D.trail[Math.min(D.trail.length - 1, D.i + 1)], f = clamp((D.d - a[2]) / ((b[2] - a[2]) || 1), 0, 1), x = a[0] + (b[0] - a[0]) * f, n = a[1] + (b[1] - a[1]) * f; if (Math.hypot(b[0] - a[0], b[1] - a[1]) > .05) D.face += wrap(Math.atan2(b[0] - a[0], b[1] - a[1]) - D.face) * Math.min(1, dt * 12); D.x = x; D.n = n;
  if (Math.floor(T * .7) !== Math.floor((T - dt) * .7)) SND.bark();
  if (Math.hypot(P.x - x, P.n - n) < .8 && P.y < .9 && P.grace <= 0) { stumble(1.1, 'ペロペロされた！', [0, 0]); D.rest = 2.6; }
  if (P.n > 2123) { D.done = true; toast('犬をまいた！'); }
}
function step(dt) {
  T += dt; for (const k of ['slideCd', 'boost', 'stun', 'fall', 'grace', 'padT']) P[k] = Math.max(0, P[k] - dt);
  input.jump = Math.max(0, input.jump - dt); input.slide = Math.max(0, input.slide - dt);
  live = dyns.filter(d => Math.abs(d.cn - P.n) < (d.wrapN ? 75 : 30));
  for (const d of live) { moveDyn(d, T); if (d.crumble) { if (d.gone > 0) d.gone = Math.max(0, d.gone - dt); else if (P.on === d && P.ground || d.t > 0) { if (!d.t) SND.crack(); d.t += dt; if (d.t > .5) { d.t = 0; d.gone = 3; } } } }
  if (P.ride) stepRide(dt); else walk(dt);
  stepDog(dt);
  for (const c of CAN) if (!c.got && Math.hypot(P.x - c.x, P.n - c.n) < 1.25 && Math.abs(P.y + .8 - c.y) < 1.5) { c.got = true; c.g.visible = false; P.boost = 3.6; cans++; SND.can(); toast('元気、注入！'); }
  if (path.length <= T * 10) path.push([+P.x.toFixed(2), +P.y.toFixed(2), +P.n.toFixed(2), +P.face.toFixed(2)]);
  if (sim) return;
  if (practice >= 0) { if (P.n >= ZONES[practice][1]) finish(); }
  else if (P.n >= ZONES[splits.length][1]) { const i = splits.push(cut(T)) - 1; if (i === NZ - 1) return finish(); SND.split(); drawSplits(); const d = rec && splits[i] - rec.splits[i]; toast(`${ZONES[i + 1][0]}へ` + (rec ? `　${diff(d)}` : '')); }
  if (Math.floor(T * 2.4) !== Math.floor((T - dt) * 2.4) && trainClock(T) < TRAIN.shut && Math.hypot(P.x - 134, P.n - 226) < 75) SND.bell();
}
function walk(dt) {
  // 足場に運ばれる
  const on = P.on; let cx = 0, cn = 0;
  if (P.ground && on) { if (on.belt) { cx = on.belt[0]; cn = on.belt[1]; } else if (on.bx) { cx = on.dx / dt; cn = on.dn / dt; if (on.spin) { cx += on.spin * (P.n - on.cn); cn -= on.spin * (P.x - on.cx); } if (on.dy) P.y = on.y1; } }
  for (const f of flows) if (P.x > f.x0 && P.x < f.x1 && P.n > f.n0 && P.n < f.n1 && P.y > f.y0 && P.y < f.y1) { const [a, b] = f.gust(T); cx += a; cn += b; }
  if (cx || cn) { const { vx, vn } = P; slideAxis('x', cx * dt); slideAxis('n', cn * dt); P.vx = vx; P.vn = vn; }
  // 動く壁に押される
  for (const d of live) if (d !== on && over(d, P.x, P.n) && P.y < d.y1 - .56 && P.y + (P.slideT > 0 ? HS : H) > d.y0 + .05) { if (d.y1 - P.y < .9 && P.vy <= 0) { P.y = d.y1; continue; } const c = [[d.x0 - RAD - P.x, 0], [d.x1 + RAD - P.x, 0], [0, d.n0 - RAD - P.n], [0, d.n1 + RAD - P.n]].filter(([a, b]) => free(P.x + a, P.n + b)).sort((a, b) => Math.abs(a[0] + a[1]) - Math.abs(b[0] + b[1]))[0]; if (c) { P.x += c[0]; P.n += c[1]; if (c[1] < 0 && P.vn > -2) P.vn = -2; } }
  let ix = input.x, iy = input.y; const il = Math.hypot(ix, iy); if (il > 1) { ix /= il; iy /= il; } if (P.stun > 0) ix = iy = 0;
  const sy = Math.sin(yaw), cy = Math.cos(yaw), wx = sy * iy + cy * ix, wn = cy * iy - sy * ix, wl = Math.hypot(wx, wn), sp = Math.hypot(P.vx, P.vn), top = P.boost > 0 ? 14.5 : 11;
  const chute = P.ground && on && on.chute; P.chute = !!chute;
  if (input.slide && P.ground && P.slideCd <= 0 && (sp > 5 || wl > .3) && P.stun <= 0) { input.slide = 0; P.slideT = .62; P.slideCd = .95; if (sp > 5) { const k = Math.max(sp, Math.min(sp + 4, top + 4)) / sp; P.vx *= k; P.vn *= k; } else { P.vx = wx / wl * 9; P.vn = wn / wl * 9; } SND.slide(); puff(5); }
  const s2 = Math.hypot(P.vx, P.vn); let tx = 0, tn = 0, acc = P.ground ? 34 : 3;
  if (chute && P.stun <= 0) { tx = wx * 9; tn = Math.max(12, Math.min(21, P.vn + 14 * dt)); acc = 40; if (Math.random() < .15) puff(1); }
  else if (P.slideT > 0) { const t = Math.max(5, s2 - 5 * dt); if (wl > .1) { const m = 1 / wl; tx = wx * m * t; tn = wn * m * t; } else { tx = P.vx / (s2 || 1) * t; tn = P.vn / (s2 || 1) * t; } acc = 16; }
  else if (wl > .05) { const t = Math.max(top * wl, s2 - (P.ground ? 7 : 1.2) * dt); tx = wx / wl * t; tn = wn / wl * t; acc = P.ground ? 52 : 26; }
  const dx = tx - P.vx, dn = tn - P.vn, dl = Math.hypot(dx, dn), k = dl > 0 ? Math.min(1, acc * dt / dl) : 0; P.vx += dx * k; P.vn += dn * k;
  if (P.slideT > 0) { P.slideT -= dt; if (P.slideT <= 0) P.slideT = blocked(P.x, P.n, P.y, H) ? .03 : 0; }
  P.air = P.ground ? 0 : P.air + dt;
  if (input.jump && P.air < .1 && P.stun <= 0 && !(P.slideT > 0 && blocked(P.x, P.n, P.y, H))) { input.jump = 0; P.vy = 8.3 + (on && on.bx && on.dy > 0 ? on.dy / dt * .5 : 0); if (on && on.bx) { P.vx += clamp(cx, -6, 6) * .6; P.vn += clamp(cn, -6, 6) * .6; } P.ground = false; P.air = 1; P.slideT = 0; SND.jump(); puff(3); }
  slideAxis('x', P.vx * dt); slideAxis('n', P.vn * dt);
  const was = P.ground, py = P.y; P.vy -= (P.vy > 0 ? 21 : 25) * dt; let ny = P.y + P.vy * dt; const sup = support(P.x, P.n, py), ss = supS;
  if (P.vy <= 0 && (ny <= sup || (was && py - sup < .56))) {
    if (ss && ss.spring) bounce(ss); else { if (!was && P.vy < -4) { SND.land(); puff(3); } P.y = sup; P.vy = 0; P.ground = true; P.on = ss; }
  } else { if (P.vy > 0 && blocked(P.x, P.n, ny, P.slideT > 0 ? HS : H)) { P.vy = 0; ny = py; } P.y = ny; P.ground = false; P.on = null; }
  if (P.ground && !(ss && (ss.bx || ss.chute || ss.belt)) && P.stun <= 0) { let ok = true; for (const [a, b] of [[.9, 0], [-.9, 0], [0, .9], [0, -.9]]) if (inVoid(P.x + a, P.n + b, 0) && Math.abs(support(P.x + a, P.n + b, P.y + .5) - P.y) > .6) ok = false; if (ok) P.safe = [P.x, P.y, P.n]; }
  const vd = VOIDS.find(v => inR(v, P.x, P.n) && P.y < v[4]); if (vd) { vd[5][0] === 'ド' ? SND.splash() : SND.hit(); return respawn(vd[5]); }
  if (Math.hypot(P.vx, P.vn) > .5) P.face += wrap(Math.atan2(P.vx, P.vn) - P.face) * (1 - Math.exp(-16 * dt));
  if (P.ground && P.slideT <= 0 && !P.chute) { P.step += Math.hypot(P.vx, P.vn) * dt; if (P.step > 2.7) { P.step = 0; SND.step(); if (P.boost > 0) puff(1); } }
  for (const d of pads) if (P.padT <= 0 && P.x > d.x0 && P.x < d.x1 && P.n > d.n0 && P.n < d.n1 && Math.abs(P.y - d.y) < .8) { P.vx = Math.sin(d.dir) * d.v; P.vn = Math.cos(d.dir) * d.v; P.boost = Math.max(P.boost, 1.4); P.padT = .5; SND.dash(); puff(8); toast('ダッシュ！', .6); }
  for (const r of rides) if (Math.hypot(P.x - r.start[0], P.n - r.start[2]) < (r.r || 1.5) && Math.abs(P.y - r.start[1]) < 1.6 && P.stun <= 0) return startRide(r);
  // ぶつかる相手
  if (P.grace <= 0) {
    const h = P.slideT > 0 ? HS : H;
    for (const m of MOB) { if (Math.abs(m.n - P.n) > 12) continue; const [x, n] = mobPos(m, T), a = P.x - x, b = P.n - n, d = Math.hypot(a, b) || 1, y = P.y - (m.y || 0); if (d < .72 && y < 1.5 && y > -1.5) { if (m.teacher) stumble(1.1, '「こら、走るな！」', [a / d * 4, b / d * 4]); else { P.vx *= .3; P.vn *= .3; P.slideT = 0; P.grace = .9; shake = .12; SND.land(); toast('すみません！'); } break; } }
    for (const c of CAR) { if (Math.abs(c.n - P.n) > 1.25) continue; const x = carX(c, T); if (Math.abs(P.x - x) < 2.4 && P.y < c.h + .25) { if (P.vy < 0 && P.y > c.h * .6) { P.vy = 9.5; SND.spring(); toast('屋根ジャンプ！'); } else stumble(1.3, '車に注意！', [c.d * 7, (Math.sign(P.n - c.n) || 1) * 5]); break; } }
    for (const z of hazards) if (P.grace <= 0 && Math.abs(z.n - P.n) < (z.r || 12)) { const b = z.test(P, T, h); if (b) stumble(1, z.msg, b); }
  }
  const tx0 = trainX(T); if (tx0 !== null && P.n > 222.6 && P.n < 231.6 && P.y < 3.5 && P.x > tx0 - 9 && P.x < tx0 + 66) { Object.assign(P, { x: 134, n: 218, y: 0, vx: 0, vn: 0, vy: 0, stun: 1.6 }); toast('線路から離れろ！'); SND.hit(); }
}
function trainX(t) { const c = trainClock(t); return c > 2.6 && c < 7.6 ? 330 - (c - 2.6) * 90 : null; }
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* 保存できない環境でも遊べる */ } };
function finish() {
  state = 'end'; SND.goal(); if (document.pointerLockElement) document.exitPointerLock(); $('bNext').hidden = practice < 0 || practice >= NZ - 1;
  if (practice >= 0) {
    const t = cut(T), z = ZONES[practice][0], b = zbest[z]; $('rank').textContent = `練習　${z}`; $('total').textContent = fmt(t); $('note').textContent = !b ? '初めての区間記録。' : t < b ? `区間記録を${(b - t).toFixed(2)}秒短縮！` : `区間記録まで、あと${(t - b).toFixed(2)}秒。`; if (!b || t < b) { zbest[z] = t; save(KEY + 'z', zbest); } $('table').innerHTML = ''; $('route').textContent = `転んだ回数 ${falls}回、缶 ${cans}本`;
  } else {
    const total = splits[NZ - 1]; prevRec = rec; const best = !rec || total < rec.time; if (best) { rec = { time: total, splits: [...splits], path }; save(KEY, rec); }
    const ri = RANKS.findIndex(r => total < r[0]); $('rank').textContent = `ただいま！ ${RANKS[ri][1]}`; $('total').textContent = fmt(total);
    $('note').textContent = (best ? (prevRec ? `自己ベスト更新！ ${(prevRec.time - total).toFixed(2)}秒短縮。` : '初めての帰宅記録。') : `自己ベストまで、あと${(total - prevRec.time).toFixed(2)}秒。`) + (ri ? `${fmt(RANKS[ri - 1][0]).replace('.00', '')}を切ると「${RANKS[ri - 1][1]}」。` : '');
    $('table').innerHTML = ZONES.map(([n], i) => { const seg = splits[i] - (splits[i - 1] || 0), d = prevRec ? seg - (prevRec.splits[i] - (prevRec.splits[i - 1] || 0)) : null; return `<tr><td>${n}</td><td>${seg.toFixed(2)}秒</td><td class="${d <= 0 ? 'up' : 'down'}">${d === null ? '' : diff(d)}</td></tr>`; }).join('');
    $('route').textContent = `転んだ回数 ${falls}回、缶 ${cans}本`;
  }
  setTimeout(() => { if (state === 'end') { $('hud').hidden = true; $('end').hidden = false; $('bAgain').focus(); } }, 1500);
}

/* ============ 表示 ============ */
let toastT = 0; function toast(s, len = 1.1) { $('toast').textContent = s; $('toast').classList.add('on'); toastT = len; }
function drawSplits() {
  if (practice >= 0) { const [n] = ZONES[practice], b = zbest[n]; $('splits').innerHTML = `<li class="now"><span>${n}</span><i></i><b>${b ? fmt(b) : '練習'}</b></li>`; return; }
  const a = clamp(splits.length - 2, 0, NZ - 5); $('splits').innerHTML = ZONES.slice(a, a + 5).map(([n], j) => { const i = a + j, s = splits[i], b = rec && rec.splits[i], d = s !== undefined && b ? s - b : null; return `<li class="${s !== undefined ? 'done' : i === splits.length ? 'now' : ''}"><span>${n}</span><i class="${d <= 0 ? 'up' : 'down'}">${d === null ? '' : diff(d)}</i><b>${s !== undefined ? fmt(s) : b ? fmt(b) : '—'}</b></li>`; }).join('');
}
function showBest() { $('best').textContent = rec ? `自己ベスト ${fmt(rec.time)}。青い影が、その時の自分。` : ''; }
const mg = $('map').getContext('2d'), GREEN = new Set([WALK.park, WALK.lot, WALK.garden, WALK.land]);
function drawMap() {
  const z = 2.3, S = 264, X = x => S / 2 + (x - P.x) * z, N = n => S / 2 - (n - P.n) * z, R = S / 2 / z + 5, hit = r => r[1] > P.x - R && r[0] < P.x + R && r[3] > P.n - R && r[2] < P.n + R; mg.fillStyle = '#5b3f6e'; mg.fillRect(0, 0, S, S);
  for (const r of walkRects) if (hit(r)) { mg.fillStyle = GREEN.has(r) ? '#c3cf83' : '#ffe9cf'; mg.fillRect(X(r[0]), N(r[3]), (r[1] - r[0]) * z, (r[3] - r[2]) * z); }
  for (const v of VOIDS) if (hit(v)) { mg.fillStyle = v[5][0] === 'ド' ? '#7d9fd0' : '#8a6f8a'; mg.fillRect(X(v[0]), N(v[3]), (v[1] - v[0]) * z, (v[3] - v[2]) * z); }
  mg.fillStyle = '#c99a6a'; for (const L of [near(P.n - 32), near(P.n), near(P.n + 32)]) for (const s of L) if (s.y1 > P.y - 3 && s.y0 < P.y + 2 && s.y1 - P.y < 14) mg.fillRect(X(s.x0), N(s.n1), Math.max(2, (s.x1 - s.x0) * z), Math.max(2, (s.n1 - s.n0) * z)); mg.fillStyle = '#e8662f'; for (const d of live) mg.fillRect(X(d.x0), N(d.n1), (d.x1 - d.x0) * z, (d.n1 - d.n0) * z); if (P.x > 96 && P.n > 215 && P.n < 300) { mg.fillStyle = '#e8343f'; mg.fillRect(X(96), N(269), 8 * z, 18 * z); }
  mg.strokeStyle = '#ffb400'; mg.lineWidth = 5; mg.lineJoin = 'round'; mg.beginPath(); NAV.forEach(([x, n], i) => i ? mg.lineTo(X(x), N(n)) : mg.moveTo(X(x), N(n))); mg.stroke();
  let hx = (HOME_X - P.x) * z, hy = -(HOME_N - P.n) * z; const d = Math.hypot(hx, hy), m = S / 2 - 20; if (d > m) { hx *= m / d; hy *= m / d; } mg.fillStyle = '#e8343f'; mg.beginPath(); mg.arc(S / 2 + hx, S / 2 + hy, 14, 0, 7); mg.fill(); mg.fillStyle = '#fff'; mg.font = '800 17px sans-serif'; mg.textAlign = 'center'; mg.textBaseline = 'middle'; mg.fillText('家', S / 2 + hx, S / 2 + hy + 1);
  if (dog.on && !dog.done) { mg.fillStyle = '#a0522d'; mg.beginPath(); mg.arc(X(dog.x), N(dog.n), 8, 0, 7); mg.fill(); }
  mg.save(); mg.translate(S / 2, S / 2); mg.rotate(P.face); mg.fillStyle = '#2a1c46'; mg.beginPath(); mg.moveTo(0, -15); mg.lineTo(10, 11); mg.lineTo(0, 5); mg.lineTo(-10, 11); mg.fill(); mg.restore();
}
{ // 地面の矢印
  const s = new THREE.Shape(); [[-1.1, -.6], [0, .35], [1.1, -.6], [1.1, .05], [0, 1], [-1.1, .05]].forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); const g = new THREE.ShapeGeometry(s); g.rotateX(-E); const m = new THREE.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: .85, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  for (let i = 1; i < NAV.length; i++) { const [a, b] = NAV[i - 1], [c, d] = NAV[i], L = Math.hypot(c - a, d - b), f = Math.atan2(c - a, d - b), k = Math.max(1, Math.round(L / 20)); if (L > 90 && (b === 1388 || b === 1824)) continue; if (b === 488) continue; for (let j = 0; j < k; j++) { const u = (j + .5) / k, x = a + (c - a) * u, n = b + (d - b) * u, L2 = near(n).filter(q => over(q, x, n) && q.y1 < 19), t = Math.max(0, ...L2.map(q => q.y1)); if (!L2.length && inVoid(x, n) || L2.some(q => q.ya !== undefined || q.spring) || (t > 0 && t < 5 && t !== .5)) continue; const q = new THREE.Mesh(g, m); q.position.set(x, t + .05, -n); q.rotation.y = -f; q.renderOrder = 1; hold(q, n); } }
}
let camD = 5.6; const camP = new THREE.Vector3(), camL = new THREE.Vector3();
function placeCamera(dt, now) {
  if (state === 'title') { const a = Math.sin(now * .12) * .3; camera.position.set(2.2 + a, 1.25, 3.6); camera.lookAt(-.9, 2.5, -12); camera.fov = 62; camera.updateProjectionMatrix(); return; }
  if (state === 'end') { const f = Math.sin(now * .5) * .5; camP.set(P.x - Math.sin(yaw + f) * 4.6, P.y + 1.9, -(P.n - Math.cos(yaw + f) * 4.6)); camera.position.lerp(camP, 1 - Math.exp(-3 * dt)); camera.lookAt(P.x, P.y + 1.3, -P.n); return; }
  const fx = Math.sin(yaw), fn = Math.cos(yaw), cp = Math.cos(pitch), spd = Math.hypot(P.vx, P.vn), want = (P.ride ? 7.5 : 5.4) + clamp(spd - 11, 0, 9) * .12, ty = P.vis + 1.55;
  let d = want; for (let q = .6; q < want; q += .3) { const x = P.x - fx * cp * q, n = P.n - fn * cp * q, y = ty + Math.sin(pitch) * q; if (nearCam(n).some(s => x > s.x0 - .25 && x < s.x1 + .25 && n > s.n0 - .25 && n < s.n1 + .25 && y < s.y1 + .1 && y > s.y0 - .25)) { d = Math.max(1.4, q - .3); break; } }
  camD += (d - camD) * (1 - Math.exp(-(d < camD ? 20 : 4) * dt)); shake = Math.max(0, shake - dt); const j = shake * .5;
  camera.position.set(P.x - fx * cp * camD + (Math.random() - .5) * j, Math.max(.4, ty + Math.sin(pitch) * camD + (Math.random() - .5) * j), -(P.n - fn * cp * camD)); camL.set(P.x + fx * 2, ty - .1, -(P.n + fn * 2)); camera.lookAt(camL);
  const f = (innerWidth < innerHeight ? 76 : 66) + clamp(spd - 9, 0, 10) * 1.6; camera.fov += (f - camera.fov) * (1 - Math.exp(-6 * dt)); camera.updateProjectionMatrix();
}
const placeDyn = (d, t) => { const [x, y, n] = d.off(t), k = d.mesh.userData.kind, top = d.bx[5] + y; d.mesh.position.set(d.cx + x, k === 'box' ? top - (d.bx[5] - d.bx[4]) / 2 : k === 'girder' || k === 'boat' || k === 'lotus' ? top : top - (d.bx[5] - d.bx[4]), -(d.cn + n)); };
for (const [, f] of animated) f(0); for (const d of dyns) if (d.mesh) placeDyn(d, 0); cart.position.set(102, 15.1, -1387.5); dogG.position.set(146, 0, -1962); const roam = scene.children.filter(o => (o.isMesh || o.isGroup) && !o.userData.stay && o !== sky && ![...groups.values()].includes(o) && ![hero, ghost, ...MOB.map(m => m.c)].some(c => c.g === o) && !puffs.some(p => p.m === o));
function world(dt, now) {
  const t = state === 'title' ? now : T, cz0 = -camera.position.z; uT.value = now;
  for (const [c, g] of groups) { const a = c * CH - cz0, b = cz0 - (c + 1) * CH; g.visible = Math.max(a, b) < VIEW; } for (const [m, c] of smalls) m.visible = Math.max(c * CH - cz0, cz0 - (c + 1) * CH) < NEAR; hills.visible = cz0 > 790 - VIEW && cz0 < 1020 + VIEW;
  for (const o of roam) { const far = Math.abs(o.position.z - camera.position.z) > VIEW; if (far) { o.visible = false; o.userData.off = 1; } else if (o.userData.off) { o.visible = true; o.userData.off = 0; } }
  for (const [n, f, r = VIEW] of animated) if (Math.abs(n - cz0) < r + 40) f(t);
  for (const d of dyns) if (d.mesh && Math.abs(d.cn - cz0) < VIEW + 60) placeDyn(d, t);
  const rk = P.ride && P.ride.r.kind; P.vis += (P.y - P.vis) * (1 - Math.exp(-(P.ground ? 18 : 60) * dt)); if (rk || Math.abs(P.y - P.vis) > 3) P.vis = P.y; hero.g.position.set(P.x, P.vis + (rk === 'cart' ? .35 : 0), -P.n); hero.g.rotation.y = -P.face;
  if (rk === 'cart') { cart.position.set(P.x, P.y, -P.n); cart.rotation.y = Math.PI - P.face; } else cart.position.set(102, 15.1, -1387.5), cart.rotation.y = Math.PI;
  if (state === 'title') { hero.g.position.set(innerWidth > innerHeight ? 2.55 : 1.62, innerWidth > innerHeight ? .3 : 0, .9); hero.g.rotation.y = 2.75; }
  const spd = Math.hypot(P.vx, P.vn); pose(hero, state === 'run' || window.__pose ? spd : 0, dt, state === 'end' ? 'cheer' : rk === 'cart' ? 'sit' : rk === 'zip' ? 'hang' : P.fall > .25 ? 'fall' : P.slideT > 0 || P.chute ? 'slide' : !P.ground && P.air > .06 && state === 'run' ? 'air' : 'run', now);
  for (const m of MOB) { const far = Math.abs(m.n - cz0) > 125; if (far) { m.c.g.visible = false; continue; } const [x, n, vx, vn] = mobPos(m, t); m.c.g.position.set(x, m.y || 0, -n); const d = Math.hypot(camera.position.x - x, camera.position.z + n), v = Math.hypot(vx, vn) * m.w; m.c.g.visible = d < 110; m.c.line.visible = d < 24; detail(m.c, d < 12); m.c.mesh.castShadow = d < 40; if (d >= 110) continue; m.face = m.face === undefined ? Math.atan2(vx, vn) : m.face + wrap(Math.atan2(vx, vn) - m.face) * Math.min(1, dt * 7); m.c.g.rotation.y = -m.face; pose(m.c, v, dt, 'run', t + m.p); }
  for (const c of CAR) c.g.position.set(carX(c, t), 0, -c.n);
  { const run = dog.on && !dog.done && dog.rest <= 0, a = t * 17; dogG.position.set(dog.x, run ? Math.abs(Math.sin(a)) * .16 : 0, -dog.n); dogG.rotation.set(run ? Math.sin(a) * .1 : 0, Math.PI - dog.face, 0, 'YXZ'); legs.forEach((l, i) => { l.rotation.x = run ? Math.sin(a + (i < 2 ? 0 : 2.4) + i * .4) * .9 : 0; }); }
  const tx = trainX(t); train.visible = tx !== null && Math.abs(cz0 - 226) < VIEW; if (tx !== null) train.position.set(tx, 0, -225.2);
  const shut = trainClock(t) < TRAIN.shut; for (const [g, s] of bars) g.rotation.z += ((shut ? 0 : s * 1.4) - g.rotation.z) * Math.min(1, dt * 5); for (const [m, d] of lamps) m.material.color.set(shut && (Math.floor(t * 2.4) % 2 === 0) === (d > 0) ? 0xff2a3a : 0x501820);
  for (const c of CAN) { c.g.rotation.y = now * 2.4; c.g.position.y = c.y + Math.sin(now * 3 + c.x) * .12; if (c.got) c.g.visible = false; }
  for (const p of puffs) if (p.t > 0) { p.t -= dt; p.m.position.x += p.vx * dt; p.m.position.z += p.vz * dt; p.m.position.y += dt; p.m.scale.setScalar(1.8 - p.t * 2); p.m.material.opacity = Math.max(0, p.t * 1.4); if (p.t <= 0) p.m.visible = false; }
  const gp = rec && practice < 0 && state !== 'end' && state !== 'title' ? rec.path : null; ghost.g.visible = !!gp && T > .15;
  if (gp) { const i = Math.min(gp.length - 1, Math.floor(T * 10)), a = gp[i], b = gp[Math.min(gp.length - 1, i + 1)], f = clamp(T * 10 - i, 0, 1); ghost.g.position.set(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, -(a[2] + (b[2] - a[2]) * f)); ghost.g.rotation.y = -a[3]; pose(ghost, Math.min(16, Math.hypot(b[0] - a[0], b[2] - a[2]) * 10), dt); if (Math.hypot(ghost.g.position.x - P.x, -ghost.g.position.z - P.n) < 1.6) ghost.g.visible = false; }
  goal.material.opacity = .26 + Math.sin(now * 3) * .08; timeOfDay(state === 'title' ? 0 : P.n); fireworks(t, state !== 'title' && P.n > 1640);
  const cx = state === 'title' ? 0 : P.x, cz = state === 'title' ? 0 : -P.n, cy = state === 'title' ? 0 : P.vis * .8, q = .15; sun.target.position.set(Math.round(cx / q) * q, cy, Math.round(cz / q) * q); sun.position.set(sun.target.position.x + SUN.x * 80, cy + SUN.y * 80, sun.target.position.z + SUN.z * 80); sky.position.set(camera.position.x, camera.position.y * .7, camera.position.z);
}
const WORDS = ['きりーつ', 'れい', 'さようなら！']; let word = -1;
function begin(z = practice) { practice = z; audioOn(); reset(); P.told = false; state = 'count'; count = 0; word = -1; $('title').hidden = $('end').hidden = $('pause').hidden = true; $('hud').hidden = false; canvas.focus({ preventScroll: true }); SND.chime(); }
function pause(on) { if (on && state === 'run') { state = 'pause'; $('pause').hidden = false; $('bResume').focus(); if (document.pointerLockElement) document.exitPointerLock(); } else if (!on && state === 'pause') { state = 'run'; $('pause').hidden = true; canvas.focus({ preventScroll: true }); } }
function toTitle() { practice = -1; reset(); state = 'title'; $('end').hidden = $('hud').hidden = $('pause').hidden = true; $('title').hidden = false; showBest(); }

const STEP = 1 / 120; let last = performance.now(), acc = 0, frames = 0, slow = 0, ratio = Math.min(devicePixelRatio || 1, coarse ? 1.6 : 2);
function resize() { renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();
function frame(ms) {
  requestAnimationFrame(frame); const dt = Math.min(.05, Math.max(0, (ms - last) / 1000)); last = ms; const now = ms / 1000;
  // 重い端末では画質を下げて速さを保つ
  slow += dt > .026 ? 1 : 0; if (++frames >= 90) { if (slow > 45) { if (ratio > .8) { ratio = Math.max(.75, ratio * .8); resize(); } else if (sun.castShadow && !window.__bot) sun.castShadow = false; } frames = slow = 0; }
  readKeys();
  if (state === 'count') { count += dt; const w = Math.floor(count / .65); if (w !== word && w < 3) { word = w; toast(WORDS[w], w === 2 ? .8 : 1); } if (w >= 2) { state = 'run'; acc = 0; } }
  if (state === 'run') {
    acc += dt; while (acc >= STEP && state === 'run') { step(STEP); acc -= STEP; }
    look = Math.max(0, look - dt); const sp = Math.hypot(P.vx, P.vn);
    if (sp > 2 && !look) { const d = wrap(Math.atan2(P.vx, P.vn) - yaw), back = Math.abs(d) > 2.3; yaw += d * (1 - Math.exp(-(back ? .4 : 2.6) * dt)); pitch += (.3 - pitch) * (1 - Math.exp(-1.2 * dt)); }
    $('time').textContent = fmt(T); $('kmh').textContent = `時速${Math.round(sp * 3.6)}キロ`; $('bar').firstChild.style.width = clamp(sp / 21 * 100, 0, 100) + '%';
  } else if (state === 'count') $('time').textContent = '0.00';
  if (state !== 'pause') { world(dt, now); if (toastT > 0 && (toastT -= dt) <= 0) $('toast').classList.remove('on'); placeCamera(dt, now); }
  if (!$('hud').hidden) drawMap(); music(); renderer.render(scene, camera);
}

/* ============ 操作 ============ */
const keys = new Set(), stick = { id: null, x: 0, y: 0, ox: 0, oy: 0 };
function readKeys() { const h = (...k) => k.some(c => keys.has(c)) ? 1 : 0; if (window.__bot) return; input.x = clamp(h('KeyD', 'ArrowRight') - h('KeyA', 'ArrowLeft') + stick.x, -1, 1); input.y = clamp(h('KeyW', 'ArrowUp') - h('KeyS', 'ArrowDown') + stick.y, -1, 1); }
addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return; const playing = state === 'run' || state === 'count';
  if (playing && /^(Space|Arrow)/.test(e.code)) e.preventDefault(); if (e.repeat) return; keys.add(e.code);
  if (playing) { if (e.code === 'Space') input.jump = .13; if (/^Shift|KeyC/.test(e.code)) input.slide = .13; }
  if (e.code === 'KeyR' && state !== 'title') begin(); if (e.code === 'KeyP' || e.code === 'Escape') state === 'pause' ? pause(false) : pause(true);
});
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => { keys.clear(); pause(true); }); document.addEventListener('visibilitychange', () => document.hidden && pause(true));
const looks = new Map(); const turn = (dx, dy, k) => { yaw = wrap(yaw + dx * k); pitch = clamp(pitch + dy * k * .7, -.05, 1.05); look = .9; };
const knob = $('stick').firstElementChild;
function stickSet(dx, dy) { const l = Math.hypot(dx, dy), m = Math.min(1, 46 / (l || 1)); knob.style.transform = `translate(${dx * m}px,${dy * m}px)`; const v = l < 8 ? 0 : Math.min(1, l / 38); stick.x = l ? dx / l * v : 0; stick.y = l ? -dy / l * v : 0; }
canvas.addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && e.clientX < innerWidth * .5 && stick.id === null) { stick.id = e.pointerId; stick.ox = e.clientX; stick.oy = e.clientY; $('stick').style.left = e.clientX + 'px'; $('stick').style.top = e.clientY + 'px'; stickSet(0, 0); } else looks.set(e.pointerId, [e.clientX, e.clientY]); try { canvas.setPointerCapture(e.pointerId); } catch (_) { } });
canvas.addEventListener('pointermove', e => { if (e.pointerId === stick.id) return stickSet(e.clientX - stick.ox, e.clientY - stick.oy); const p = looks.get(e.pointerId); if (p) { turn(e.clientX - p[0], e.clientY - p[1], .0052); p[0] = e.clientX; p[1] = e.clientY; } });
const up = e => { looks.delete(e.pointerId); if (e.pointerId === stick.id) { stick.id = null; stickSet(0, 0); $('stick').style.left = ''; $('stick').style.top = ''; } }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
canvas.addEventListener('contextmenu', e => e.preventDefault());
$('bJump').addEventListener('pointerdown', e => { e.preventDefault(); input.jump = .13; }); $('bSlide').addEventListener('pointerdown', e => { e.preventDefault(); input.slide = .13; });
$('bStart').addEventListener('click', () => begin(-1)); for (const id of ['bAgain', 'bRetry', 'bRetry2']) $(id).addEventListener('click', () => begin());
$('zones').innerHTML = '<option value="">区間を選んで練習</option>' + ZONES.map(([n], i) => `<option value="${i}">${i + 1}　${n}</option>`).join(''); $('zones').addEventListener('change', e => { const v = e.target.value; e.target.value = ''; e.target.blur(); if (v !== '') begin(+v); });
$('bNext').addEventListener('click', () => begin(practice + 1));
$('bPause').addEventListener('click', () => pause(true)); $('bResume').addEventListener('click', () => pause(false)); $('bHome').addEventListener('click', toTitle);
$('bSound').addEventListener('click', () => { muted = !muted; $('bSound').textContent = muted ? '音：なし' : '音：あり'; audioOn(); if (master) master.gain.value = muted ? 0 : .5; });

reset(); showBest(); requestAnimationFrame(frame);
window.__kitaku = { scene, camera, renderer, person, pose, hero, P, input, step, begin, reset, solids, dyns, rides, CANS, ZONES, finishZone: () => practice, get T() { return T; }, set T(v) { T = v; }, get state() { return state; }, set state(v) { state = v; }, set yaw(v) { yaw = v; }, set pitch(v) { pitch = v; }, get splits() { return splits; }, get falls() { return falls; }, snap: () => ({ P: { ...P }, T, falls, cans, dog: { ...dog }, tl: dog.trail.length, pl: path.length, can: CAN.map(c => c.got), dy: dyns.map(d => [d.t, d.gone]), told: P.told }), back(s) { Object.assign(P, s.P); if (s.P.ride) P.ride = { ...s.P.ride }; T = s.T; falls = s.falls; cans = s.cans; Object.assign(dog, s.dog); dog.trail.length = s.tl; path.length = s.pl; CAN.forEach((c, i) => c.got = s.can[i]); dyns.forEach((d, i) => { [d.t, d.gone] = s.dy[i]; if (Math.abs(d.cn - P.n) < 75) moveDyn(d, T); }); }, set sim(v) { sim = v; } }; // 動作確認用
