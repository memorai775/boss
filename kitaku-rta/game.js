'use strict';
{
const $ = id => document.getElementById(id);
if (!window.THREE) { $('best').textContent = '3D表示の部品を読み込めませんでした。通信を確認して開き直してください。'; throw new Error('three.js missing'); }

/* ============ 町の地図 ============
   座標: x = 東, n = 北（three.js では z = -n）。単位はメートル */
// 歩ける場所 [x0,x1,n0,n1]
const WALK = {
  yard: [-28, 28, -8, 50], A: [-6, 6, 49, 162], park: [5, 60, 92, 151], B: [-6, 140, 150, 162],
  alley: [84, 88, 161, 236], C: [128, 140, 161, 235], D: [80, 160, 234, 252], river: [80, 160, 251, 269],
  E: [90, 162, 268, 284], lot: [112, 150, 283, 318], H: [149, 160, 283, 327],
};
const RIVER = [252, 268], BRIDGE = [96, 104], TRACK = [222, 232], HOME_N = 324.5;
const inR = (r, x, n) => x >= r[0] && x <= r[1] && n >= r[2] && n <= r[3];
const walkRects = Object.values(WALK);
const canStand = (x, n) => walkRects.some(r => inR(r, x, n));
const SPLITS = [['校門', n => n >= 51], ['商店街', n => n >= 150], ['線路', n => n >= 234], ['川', n => n >= 268.4], ['自宅', n => n >= HOME_N]];
// 踏切は計測時刻だけで決まる（毎回同じ）
const TRAIN = { from: 29, cycle: 26, shut: 8 };
const trainClock = t => (((t - TRAIN.from) % TRAIN.cycle) + TRAIN.cycle) % TRAIN.cycle;

let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const pick = a => a[Math.floor(rnd() * a.length)];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

/* ============ 描画の土台 ============ */
const canvas = $('view');
const coarse = matchMedia('(pointer:coarse)').matches;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: !coarse, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xf2a072, 60, 240);
const camera = new THREE.PerspectiveCamera(66, 1, .1, 900);
scene.add(new THREE.HemisphereLight(0xffd9c0, 0x7a5a78, .82));
const sun = new THREE.DirectionalLight(0xffb873, .85);
sun.castShadow = true;
sun.shadow.mapSize.set(coarse ? 1024 : 2048, coarse ? 1024 : 2048);
Object.assign(sun.shadow.camera, { left: -38, right: 38, top: 38, bottom: -38, near: 1, far: 160 });
sun.shadow.bias = -.0012; sun.shadow.normalBias = .04;
scene.add(sun, sun.target);
const SUN = new THREE.Vector3(-.75, .62, -.55).normalize();

const lam = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, ...o });
const solids = [], camSolids = [];
const batches = { box: [], roof: [], glow: [], pole: [], leaf: [] };
// 箱: 見た目と当たり判定。solid=false なら見た目だけ
function box(x0, x1, n0, n1, y0, y1, color, solid = true) {
  batches.box.push([(x0 + x1) / 2, (y0 + y1) / 2, -(n0 + n1) / 2, x1 - x0, y1 - y0, n1 - n0, color]);
  if (solid) solids.push({ x0, x1, n0, n1, y0, y1 });
}
const deco = (x0, x1, n0, n1, y0, y1, c) => box(x0, x1, n0, n1, y0, y1, c, false);
const glow = (x, y, n, w, h, d, c) => batches.glow.push([x, y, -n, w, h, d, c]);
const pole = (x, n, y0, y1, r, c) => batches.pole.push([x, (y0 + y1) / 2, -n, r * 2, y1 - y0, r * 2, c]);
function tree(x, n, s = 1, solid = true, c) {
  pole(x, n, 0, 2.2 * s, .2 * s, 0x6b4636);
  const col = c || pick([0xd8623a, 0xe08a35, 0xc74b3c, 0x7f8a45]);
  for (const [dx, y, dn, r] of [[0, 3.6, 0, 1.7], [.9, 3, .4, 1.1], [-.8, 3.1, -.5, 1.2]]) batches.leaf.push([x + dx * s, y * s, -(n + dn * s), r * 2 * s, r * 1.8 * s, r * 2 * s, col]);
  if (solid) solids.push({ x0: x - .3 * s, x1: x + .3 * s, n0: n - .3 * s, n1: n + .3 * s, y0: 0, y1: 2.6 * s });
}
function textSign(text, x, y, n, w, h, bg, fg, rot = 0, vertical = false) {
  const c = document.createElement('canvas'), k = 256 / Math.max(w, h);
  c.width = Math.round(w * k); c.height = Math.round(h * k);
  const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  const chars = [...text];
  if (vertical) {
    const fs = Math.min(c.width * .74, c.height * .92 / chars.length);
    g.font = `800 ${fs}px "M PLUS 1p","Hiragino Sans","Noto Sans CJK JP",sans-serif`;
    chars.forEach((ch, i) => g.fillText(ch, c.width / 2, c.height / 2 + (i - (chars.length - 1) / 2) * fs * 1.03));
  } else {
    g.font = `800 ${Math.min(c.height * .72, c.width * .92 / chars.length)}px "M PLUS 1p","Hiragino Sans","Noto Sans CJK JP",sans-serif`;
    g.fillText(text, c.width / 2, c.height / 2);
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), side: THREE.DoubleSide }));
  m.position.set(x, y, -n); m.rotation.y = rot; scene.add(m);
  return m;
}

/* ---- 地面 ---- */
function flat(x0, x1, n0, n1, y, color) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, n1 - n0), lam(color, { side: THREE.DoubleSide }));
  m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, y, -(n0 + n1) / 2); m.receiveShadow = true; scene.add(m); return m;
}
const GROUND = 0xb59a7c, ROAD = 0x77707f, WHITE = 0xf3ead9;
flat(-260, 400, -200, RIVER[0], -.03, GROUND); flat(-260, 400, RIVER[1], 620, -.03, GROUND);
flat(-28, 28, -8, 50, 0, 0xd9b586);
flat(-6, 6, 50, 150, 0, ROAD); flat(-6, 60, 150, 162, 0, ROAD); flat(60, 128, 150, 162, 0, 0xd8a88c); flat(128, 140, 150, 234, .0, ROAD);
flat(5.9, 60, 92, 150, .0, 0xc7a75f); flat(84, 88, 162, 236, 0, 0x6d6472);
flat(-120, 300, 236, 247, 0, ROAD); flat(-120, 300, 270, 283, 0, ROAD); flat(150, 160, 283, 327, 0, ROAD); flat(112, 149.9, 283.1, 318, .0, 0xa99a52);
const water = flat(-260, 400, RIVER[0], RIVER[1], -1.25, 0xf0906a); water.material = new THREE.MeshPhongMaterial({ color: 0x4f6f9c, specular: 0x8a6040, shininess: 50, emissive: 0x2a2848 });
deco(-260, 400, RIVER[0] - .4, RIVER[0], -2, .02, 0x9a8f92); deco(-260, 400, RIVER[1], RIVER[1] + .4, -2, .02, 0x9a8f92);
// 白線・矢印（おすすめの道順）
const line = (x0, x1, n0, n1) => flat(x0, x1, n0, n1, .015, WHITE);
line(-5.4, -5.2, 52, 149); line(5.2, 5.4, 52, 92); line(129, 129.2, 163, 220); line(138.8, 139, 163, 220);
for (let x = -110; x < 290; x += 8) { line(x, x + 4, 241.4, 241.6); line(x, x + 4, 276.4, 276.6); }
for (let i = 0; i < 6; i++) { line(129 + i * 1.9, 130.1 + i * 1.9, 236.5, 240.5); line(151 + i * 1.5, 151.9 + i * 1.5, 279, 282.4); }
function arrow(x, n, dir) {
  const s = new THREE.Shape(); [[-.35, -2], [.35, -2], [.35, .4], [1.1, .4], [0, 2.2], [-1.1, .4], [-.35, .4]].forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p));
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), lam(0xffd23f)); m.rotation.set(-Math.PI / 2, 0, -dir); m.position.set(x, .03, -n); m.receiveShadow = true; scene.add(m);
}
const E = Math.PI / 2;
[[0, 60, 0], [0, 110, 0], [0, 146, 0], [14, 156, E], [64, 156, E], [112, 156, E], [134, 172, 0], [134, 206, 0], [124, 241, -E], [112, 241, -E], [100, 249, 0], [108, 277, E], [138, 277, E], [155, 290, 0], [155, 312, 0]].forEach(a => arrow(...a));

/* ---- 学校 ---- */
deco(-34, 34, -26, -9, 0, 13, 0xf0dcc0); camSolids.push({ x0: -34, x1: 34, n0: -26, n1: -9, y0: 0, y1: 13 });
deco(-4, 4, -9, -7.4, 3.2, 3.6, 0xc9634a); deco(-5, 5, -12, -8.6, 13, 17, 0xf0dcc0);
for (let f = 0; f < 3; f++) for (let i = -8; i <= 8; i++) if (f || Math.abs(i) > 1) glow(i * 3.8, 2.4 + f * 4, -8.95, 2.6, 1.9, .12, rnd() < .35 ? 0xffe19a : 0x8c93b8);
glow(0, 1.6, -8.9, 4, 3, .1, 0xffe6ae);
{ const c = new THREE.Mesh(new THREE.CircleGeometry(1.4, 28), new THREE.MeshBasicMaterial({ color: 0xfffbe8 })); c.position.set(0, 15, 8.5); c.rotation.y = Math.PI; c.material.side = THREE.DoubleSide; scene.add(c); glow(0, 15.4, -8.4, .16, 1, .06, 0x2a1c46); glow(.35, 15, -8.4, .8, .16, .06, 0x2a1c46); }
box(-28, -6, 49.6, 50.2, 0, 2.3, 0xe9d3b4); box(6, 28, 49.6, 50.2, 0, 2.3, 0xe9d3b4);
box(-7, -6, 49.2, 50.6, 0, 3, 0xb5654a); box(6, 7, 49.2, 50.6, 0, 3, 0xb5654a);
textSign('夕焼高校', 6.5, 1.8, 49.1, .7, 2, '#2a1c46', '#fff6e8', 0, true);
[[-20, 40], [-20, 26], [-20, 12], [20, 40], [20, 26], [20, 12]].forEach(([x, n]) => tree(x, n, 1.25, true, 0xe08a35));
box(-11, -7, 18, 20, 0, .55, 0xb5654a); box(8, 12, 30, 31, 0, 1, 0x4d7ba8); // 花壇・ベンチ
deco(-10.8, -7.2, 18.2, 19.8, .55, .8, 0xd84a5a);

/* ---- 通学路 ---- */
const cone = (x, n) => { pole(x, n, 0, .8, .2, 0xe8343f); deco(x - .3, x + .3, n - .3, n + .3, 0, .08, 0xe8343f); };
function kei(x, n, c, along = 'n') { const [a, b] = along === 'n' ? [.8, 1.7] : [1.7, .8]; box(x - a, x + a, n - b, n + b, .35, 1.15, c); box(x - a * .92, x + a * .92, n - b * .75, n + b * .75, 1.15, 1.9, 0x3d3a55); deco(x - a, x + a, n - b * .7, n - b * .4, 0, .5, 0x2b2733); deco(x - a, x + a, n + b * .4, n + b * .7, 0, .5, 0x2b2733); }
kei(4.4, 68, 0xf3ead9); kei(-4.4, 112, 0x5b8fb0);
box(-6, 6, 83.8, 84.1, .95, 1.25, 0xffd23f); for (let i = 0; i < 6; i++) deco(-5.6 + i * 2, -4.8 + i * 2, 83.75, 84.15, .94, 1.26, 0x2a1c46);
[-5.6, 0, 5.6].forEach(x => pole(x, 84, 0, 1.2, .07, 0x55505f)); [-3, 3].forEach(x => cone(x, 82.6));
textSign('工事中　くぐるか跳べ', 0, 2.5, 84, 5, .7, '#ffd23f', '#2a1c46'); pole(-2.4, 84, 1.2, 2.8, .05, 0x55505f); pole(2.4, 84, 1.2, 2.8, .05, 0x55505f);
[[-3, 128], [2, 131], [-1, 136]].forEach(([x, n]) => box(x - .9, x + .9, n - .5, n + .5, 0, .95, 0x4d7ba8)); // ごみ箱

/* ---- 公園（近道1） ---- */
const hedge = (x0, x1, n0, n1, h = .95) => box(x0, x1, n0, n1, 0, h, 0x6f7d3c);
hedge(5.6, 6.4, 103, 150); hedge(6, 46, 149.6, 150.4); hedge(57, 60, 149.6, 150.4);
textSign('夕焼公園', 6.2, 2.4, 91, 3, .8, '#4a6b3a', '#fff6e8', 0); pole(6.2, 91.1, 0, 2.1, .08, 0x6b4636);
box(24, 28, 108, 112, 0, .5, 0xe8343f); box(25, 27, 109, 111, .5, 1.3, 0xffd23f); // 遊具
box(34, 40, 122, 128, 0, .28, 0xd8b98a); box(34, 40, 122, 122.4, 0, .5, 0xa9805a); box(34, 40, 127.6, 128, 0, .5, 0xa9805a);
box(14, 18, 128, 128.6, 0, .5, 0xa9805a); box(44, 48, 112, 112.6, 0, .5, 0xa9805a);
pole(20, 138, 0, 3, .08, 0x4d7ba8); pole(26, 138, 0, 3, .08, 0x4d7ba8); deco(20, 26, 137.95, 138.05, 2.9, 3, 0x4d7ba8); // ぶらんこ
[22, 24].forEach(x => { deco(x - .35, x + .35, 137.8, 138.2, .6, .68, 0xe8343f); deco(x - .32, x - .28, 137.98, 138.02, .6, 3, 0x55505f); deco(x + .28, x + .32, 137.98, 138.02, .6, 3, 0x55505f); });
[[12, 97], [30, 96], [52, 100], [55, 122], [12, 140], [32, 143], [20, 118], [45, 134]].forEach(([x, n]) => tree(x, n, 1 + rnd() * .5));

/* ---- 商店街 ---- */
const SHOPS = ['八百屋', '焼き鳥', '本屋', '床屋', '豆腐', '電器店', '喫茶', '魚屋', '駄菓子', '花屋', '金物', '肉のまる', '薬局', '時計', '布団', '銭湯'];
const SC = ['#e8343f', '#2f6f8f', '#f3ead9', '#4a6b3a', '#ffd23f', '#6a3f7a'];
let si = 0; const shopRects = [];
for (const side of [0, 1]) for (let x = 60; x < 128; x += 8.5) {
  if (side && x < 89 && x + 8.5 > 83.5) { continue; }
  const n0 = side ? 162 : 141.5, n1 = side ? 170.5 : 150, face = side ? 162 : 150, s = side ? -1 : 1, h = 5.4 + rnd() * 1.8;
  deco(x + .1, x + 8.4, n0, n1, 0, h, pick([0xe6c9a5, 0xd7a98a, 0xc9b3ab, 0xe8d8bd])); shopRects.push([x, x + 8.5, n0, n1]);
  camSolids.push({ x0: x, x1: x + 8.5, n0, n1, y0: 0, y1: h });
  glow(x + 4.2, 1.35, face + s * .03, 6.8, 2.3, .08, 0xffdf9c);
  for (let i = 0; i < 5; i++) deco(x + .6 + i * 1.5, x + 2.1 + i * 1.5, face - 1 * (side ? 1 : 0), face + 1 * (side ? 0 : 1), 2.6, 2.75, i % 2 ? 0xf3ead9 : [0xe8343f, 0x2f6f8f, 0x4a6b3a][si % 3]);
  const c = SC[si % 6]; textSign(SHOPS[si++ % SHOPS.length], x + 4.25, 3.7, face + s * .08, 6, 1.4, c, c === '#f3ead9' || c === '#ffd23f' ? '#2a1c46' : '#fff6e8', side ? 0 : Math.PI);
  if (rnd() < .75) { const sx = x + 1.5 + rnd() * 4; box(sx, sx + 2, side ? 160.7 : 150.2, side ? 161.8 : 151.3, 0, .8, 0xa9805a); for (let k = 0; k < 4; k++) deco(sx + .1 + k * .47, sx + .5 + k * .47, side ? 160.9 : 150.4, side ? 161.6 : 151.1, .8, 1.05, pick([0xe8343f, 0xffa03a, 0x7f8a45, 0xffd23f])); }
}
for (const x of [60, 94, 127.5]) { pole(x, 150.4, 0, 7.4, .16, 0xe8343f); pole(x, 161.6, 0, 7.4, .16, 0xe8343f); deco(x - .2, x + .2, 150, 162, 7.2, 7.6, 0xe8343f); }
textSign('夕焼銀座商店街', 59.7, 6.4, 156, 9.6, 1.5, '#e8343f', '#fff6e8', -E);
for (let x = 66; x < 126; x += 5) for (let n = 151.5; n < 162; n += 3) { pole(x, n, 5.3, 6.1, .28, rnd() < .5 ? 0xe8343f : 0xf3ead9); } // ちょうちん
box(78, 79.2, 157, 159, 0, 1.05, 0x4d7ba8); box(98, 100, 152.6, 153.8, 0, .9, 0xa9805a); box(116, 117.2, 156, 158.4, 0, 1.05, 0x4d7ba8);

/* ---- 路地裏（近道2）と歩道橋 ---- */
textSign('歩道橋→', 83.4, 3, 161.85, 1.0, 2.0, '#4a6b3a', '#fff6e8', 0, true);
box(84, 86.2, 172, 173.2, 0, 1, 0xa9805a); box(86, 88, 179, 180.4, 0, 1.1, 0x4d7ba8);
box(84, 88, 187, 188, 1.0, 2.7, 0x9a8f92); deco(84, 88, 186.9, 187, 1.05, 1.25, 0xffd23f); // すべらないと通れない
box(84, 86, 195, 196, 0, .9, 0xa9805a);
for (let i = 0; i < 10; i++) box(84, 88, 204 + i * 1.2, 205.2 + i * 1.2, 0, .5 * (i + 1), i % 2 ? 0x8a93a8 : 0x9aa3b8);
box(84, 88, 216, 242, 4.7, 5, 0x9aa3b8); box(84, 88, 234, 234.3, 0, 4.7, 0x9aa3b8);
box(83.8, 84, 216, 242, 5, 6, 0x4a8a7a); box(88, 88.2, 216, 237.6, 5, 6, 0x4a8a7a); box(84, 88, 242, 242.2, 5, 6, 0x4a8a7a);
for (let i = 0; i < 9; i++) box(88 + i * 1.1, 89.1 + i * 1.1, 238, 242, 4.0 - i * .5, 4.5 - i * .5, i % 2 ? 0x8a93a8 : 0x9aa3b8);
[[84.4, 218], [87.6, 218], [84.4, 241.5]].forEach(([x, n]) => pole(x, n, 0, 4.7, .2, 0x8a93a8));

/* ---- 線路と踏切 ---- */
flat(-260, 400, TRACK[0] - 1, TRACK[1] + 1, -.01, 0x8f7f78);
for (const n of [224.4, 226, 228.4, 230]) deco(-260, 400, n - .07, n + .07, 0, .09, 0x4b4350);
for (let x = 40; x < 200; x += 2) { deco(x, x + .5, 223.8, 226.6, -.02, .03, 0x6b4636); deco(x, x + .5, 227.8, 230.6, -.02, .03, 0x6b4636); }
flat(128, 140, 219, 235, .1, 0x8a8090);
const lamps = [];
for (const [x, n] of [[128.6, 220.4], [139.4, 233.6]]) {
  pole(x, n, 0, 3.6, .1, 0xffd23f);
  for (const r of [E / 2, -E / 2]) { const m = new THREE.Mesh(new THREE.BoxGeometry(1.7, .24, .06), lam(0xffd23f)); m.position.set(x, 3.5, -n); m.rotation.z = r; scene.add(m); }
  for (const d of [-.45, .45]) { const m = new THREE.Mesh(new THREE.SphereGeometry(.2, 10, 8), new THREE.MeshBasicMaterial({ color: 0x501820 })); m.position.set(x + d, 2.6, -n + (n < 226 ? .15 : -.15)); scene.add(m); lamps.push([m, d]); }
}
const bars = [220.8, 233.2].map((n, i) => { const g = new THREE.Group(), m = new THREE.Mesh(new THREE.BoxGeometry(11, .14, .14), lam(0xffd23f)); m.position.x = i ? -5.5 : 5.5; g.add(m); for (let k = 0; k < 5; k++) { const b = new THREE.Mesh(new THREE.BoxGeometry(1, .15, .15), lam(0x2a1c46)); b.position.x = (i ? -1 : 1) * (1.5 + k * 2.1); g.add(b); } g.position.set(i ? 139.5 : 128.5, 1, -n); scene.add(g); return [g, i ? -1 : 1]; });
const train = new THREE.Group();
for (let c = 0; c < 4; c++) {
  const add = (w, h, d, x, y, z, m) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x + c * 18.6, y, z); o.castShadow = true; train.add(o); };
  add(18, 2.9, 2.9, 0, 2.1, 0, lam(0xf3ead9)); add(18.04, .5, 2.94, 0, 1.3, 0, lam(0xe8343f)); add(17, .7, 2.3, 0, .45, 0, lam(0x3d3a55));
  for (let i = 0; i < 6; i++) add(1.9, 1, 2.98, -7 + i * 2.8, 2.5, 0, new THREE.MeshBasicMaterial({ color: 0xffe19a }));
}
scene.add(train);

/* ---- 川・橋・飛び石 ---- */
box(BRIDGE[0], BRIDGE[1], 251, 269, -.5, 0, 0xc9634a); box(95.7, 96, 251, 269, 0, 1.05, 0xe8343f); box(104, 104.3, 251, 269, 0, 1.05, 0xe8343f);
const STONES = [[132.2, 135.2, 255, 258], [134, 137, 261.6, 264.6]];
STONES.forEach(([a, b, c, d]) => box(a, b, c, d, -2, -.05, 0xb0a5a6));
textSign('飛び石', 137.4, 1.7, 250.6, 1.9, .7, '#4a6b3a', '#fff6e8'); pole(137.4, 250.7, 0, 1.4, .06, 0x6b4636);
for (const [a, b] of [[80, 95.7], [104.3, 131], [138.6, 160]]) { deco(a, b, 251.3, 251.45, .5, .8, 0xf3ead9); for (let x = a + .5; x < b; x += 3) pole(x, 251.4, 0, .8, .07, 0xf3ead9); }
for (let i = 0; i < 26; i++) { const x = -20 + i * 9 + rnd() * 4; if (x < 78 || x > 162) tree(x, 249.5, 1, false, 0xe58c86); if (x < 88 || x > 164) tree(x + 3, 269, 1, false, 0xe58c86); }

/* ---- 空き地（近道3）と自宅 ---- */
box(122, 150, 283.9, 284.1, 0, 1.0, 0xa9805a); box(149.4, 149.6, 284, 306, 0, 1.0, 0xa9805a);
for (const [x, n, y] of [[128, 298, .8], [128, 299.8, .8], [128, 298.9, 2.2]]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.85, .85, 5, 18, 1, true), lam(0xb0a5a6, { side: THREE.DoubleSide })); m.rotation.z = E; m.position.set(x, y, -n); m.castShadow = true; scene.add(m); }
solids.push({ x0: 125.5, x1: 130.5, n0: 297.1, n1: 300.7, y0: 0, y1: 1.5 }, { x0: 125.5, x1: 130.5, n0: 298.1, n1: 299.7, y0: 1.5, y1: 2.9 });
box(138, 140, 294, 296, 0, .9, 0xa9805a); box(134, 135.4, 308, 309.4, 0, 1.2, 0xa9805a);
textSign('空き地', 122, 1.8, 283.6, 1.8, .7, '#f3ead9', '#2a1c46');
deco(149.5, 160.5, 328, 338, 0, 5.6, 0xf6e3c4); batches.roof.push([155, 5.6, -333, 12, 3, 11, 0xc7402f]); camSolids.push({ x0: 149.5, x1: 160.5, n0: 328, n1: 338, y0: 0, y1: 7 });
glow(155, 1.25, 327.95, 1.7, 2.5, .12, 0xfff0b8); glow(151.7, 1.7, 327.95, 2, 1.4, .1, 0xffdf9c); glow(158.3, 1.7, 327.95, 2, 1.4, .1, 0xffdf9c); glow(152, 4.2, 327.95, 2, 1.2, .1, 0xffdf9c); glow(158, 4.2, 327.95, 2, 1.2, .1, 0xffdf9c);
deco(153, 157, 326.4, 328, 2.8, 3, 0xc7402f); textSign('わが家', 155, 3.6, 327.8, 2.4, .8, '#2a1c46', '#ffd23f');
const goal = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 26, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xffe28a, transparent: true, opacity: .32, side: THREE.DoubleSide, depthWrite: false })); goal.position.set(155, 13, -326); scene.add(goal);

/* ---- へい（歩ける範囲の縁に自動で置く） ---- */
const inBand = (n) => (n > 219 && n < 270);
function fences() {
  const put = (x0, x1, n0, n1) => { const m = (n0 + n1) / 2, mx = (x0 + x1) / 2; if (inBand(m) && !(mx > 80 && mx < 92 && m < 222) || (n0 > 325 && x1 - x0 > 3)) return; if ((Math.abs(m - 150) < 1 || Math.abs(m - 162) < 1) && mx > 60 && mx < 128) return; if (m < 50 && m > 48) return; const c = m < 51 ? 0xe9d3b4 : pick([0xb9aaa6, 0xc9b8a8, 0xae9d9f]); deco(x0, x1, n0, n1, 0, 1.75, c); deco(x0 - .06, x1 + .06, n0 - .06, n1 + .06, 1.75, 1.87, 0x857880); };
  for (const [x0, x1, n0, n1] of walkRects) {
    for (const [e, o] of [[x0, -.2], [x1, .2]]) { let s = null; for (let n = n0; n <= n1 + .01; n++) { const open = n >= n1 || canStand(e + o, n + .5); if (!open && s === null) s = n; if (open && s !== null) { for (let a = s; a < n; a += 12) put(Math.min(e, e + o * 1.2), Math.max(e, e + o * 1.2), a, Math.min(n, a + 12)); s = null; } } }
    for (const [e, o] of [[n0, -.2], [n1, .2]]) { let s = null; for (let x = x0; x <= x1 + .01; x++) { const open = x >= x1 || canStand(x + .5, e + o); if (!open && s === null) s = x; if (open && s !== null) { for (let a = s; a < x; a += 12) put(a, Math.min(x, a + 12), Math.min(e, e + o * 1.2), Math.max(e, e + o * 1.2)); s = null; } } }
  }
}
fences();
// 行き止まりの柵
for (const [x, n] of [[79.6, 241], [160.4, 241], [89.6, 276.5], [162.4, 276.5]]) { deco(x - .1, x + .1, n - 5, n + 5, .6, 1.1, 0xffd23f); deco(x - .1, x + .1, n - 5, n + 5, 0, .2, 0xe8343f); }

/* ---- 家並み ---- */
{
  const used = [...walkRects, ...shopRects, [-300, 400, 219, 285], [-36, 36, -28, -8], [149, 161, 326, 339]];
  const hit = (a, m) => used.some(r => a[0] < r[1] + m && a[1] > r[0] - m && a[2] < r[3] + m && a[3] > r[2] - m);
  const near = (x, n) => walkRects.some(r => x > r[0] - 26 && x < r[1] + 26 && n > r[2] - 26 && n < r[3] + 26);
  for (let n = -34; n < 356; n += 2) for (let x = -56; x < 190; x += 2) {
    if (!near(x, n)) continue;
    const w = 7 + Math.floor(rnd() * 3), d = 7 + Math.floor(rnd() * 3), r = [x, x + w, n, n + d];
    if (hit(r, .7)) continue;
    used.push(r);
    const h = pick([3.4, 5.4, 5.8, 6.2]);
    deco(...r, 0, h, pick([0xf0dcc0, 0xe2c3a0, 0xd9cfc6, 0xcfa58c, 0xf3e6d2, 0xb9a3a0]));
    camSolids.push({ x0: r[0], x1: r[1], n0: r[2], n1: r[3], y0: 0, y1: h + 1.5 });
    if (rnd() < .82) batches.roof.push([x + w / 2, h, -(n + d / 2), w + 1, 1.8 + rnd(), d + 1, pick([0x4d5b7c, 0x8a4438, 0x5b4a5f, 0x6e6660, 0xa8523c])]);
    else { deco(x - .1, x + w + .1, n - .1, n + d + .1, h, h + .5, 0x9a8f92); pole(x + 2, n + 2, h, h + 2, .7, 0xb0c0cc); }
    for (let y = 1.7; y < h - 1; y += 2.7) for (const k of [.27, .73]) { const lit = () => rnd() < .45 ? 0xffd987 : 0x6d7396; glow(x + w * k, y, n - .02, 1.5, 1.2, .1, lit()); glow(x + w * k, y, n + d + .02, 1.5, 1.2, .1, lit()); glow(x - .02, y, n + d * k, .1, 1.2, 1.5, lit()); glow(x + w + .02, y, n + d * k, .1, 1.2, 1.5, lit()); }
  }
}
/* ---- 電柱と電線 ---- */
{
  const runs = [[[-6.4, 56], [-6.4, 80], [-6.4, 104], [-6.4, 128], [-6.4, 149]], [[140.4, 164], [140.4, 184], [140.4, 206], [140.4, 218]], [[-20, 235], [20, 235], [60, 235], [95, 235], [120, 235], [152, 235], [190, 235]], [[165, 284.6], [160.6, 286], [160.6, 306], [160.6, 325]], [[90, 285], [111, 285]]], pts = [];
  for (const run of runs) run.forEach(([x, n], i) => {
    pole(x, n, 0, 8.6, .15, 0x7d7078); deco(x - .9, x + .9, n - .07, n + .07, 7.8, 7.95, 0x7d7078); deco(x - .2, x + .25, n - .25, n + .25, 6.2, 7.1, 0x9a8f92);
    if (i) { const [px, pn] = run[i - 1]; for (const o of [-.8, 0, .8]) for (let k = 0; k < 8; k++) for (const t of [k / 8, (k + 1) / 8]) pts.push(px + (x - px) * t + o, 8 - Math.sin(t * Math.PI) * .9, -(pn + (n - pn) * t)); }
  });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x3a2b4c })));
}
/* ---- まとめて描く ---- */
{
  const prism = new THREE.BufferGeometry(), a = [-.5, 0, .5], b = [.5, 0, .5], c = [.5, 0, -.5], d = [-.5, 0, -.5], p = [-.5, 1, 0], q = [.5, 1, 0];
  prism.setAttribute('position', new THREE.Float32BufferAttribute([a, b, q, a, q, p, c, d, p, c, p, q, a, p, d, b, c, q].flat(), 3)); prism.computeVertexNormals();
  const geos = { box: new THREE.BoxGeometry(1, 1, 1), roof: prism, glow: new THREE.BoxGeometry(1, 1, 1), pole: new THREE.CylinderGeometry(.5, .5, 1, 10), leaf: new THREE.IcosahedronGeometry(.5, 1) };
  const o = new THREE.Object3D(), col = new THREE.Color();
  for (const k in batches) {
    const m = new THREE.InstancedMesh(geos[k], k === 'glow' ? new THREE.MeshBasicMaterial() : lam(0xffffff, { side: k === 'roof' ? THREE.DoubleSide : THREE.FrontSide }), batches[k].length);
    batches[k].forEach(([x, y, z, w, h, d2, c2], i) => { o.position.set(x, y, z); o.scale.set(w, h, d2); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, col.set(c2)); });
    m.castShadow = k !== 'glow'; m.receiveShadow = k !== 'glow'; m.frustumCulled = false; scene.add(m);
  }
}
/* ---- 空・太陽・山 ---- */
const sky = new THREE.Group(); scene.add(sky);
{
  const c = document.createElement('canvas'); c.width = 8; c.height = 512; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 512);
  [[0, '#4b3a7c'], [.24, '#a7588a'], [.38, '#ee7a62'], [.47, '#ffb765'], [.51, '#ffd993'], [.56, '#f2a072'], [1, '#f2a072']].forEach(s => gr.addColorStop(...s)); g.fillStyle = gr; g.fillRect(0, 0, 8, 512);
  const basic = o => new THREE.MeshBasicMaterial({ fog: false, depthWrite: false, ...o });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(700, 24, 24), basic({ map: new THREE.CanvasTexture(c), side: THREE.BackSide })); dome.renderOrder = -5; sky.add(dome);
  const at = (m, az, y, r) => { m.position.set(Math.sin(az) * r, y, -Math.cos(az) * r); m.rotation.y = -az; m.renderOrder = -3; sky.add(m); return m; };
  at(new THREE.Mesh(new THREE.CircleGeometry(62, 40), basic({ color: 0xffc77a, transparent: true, opacity: .35 })), -.42, 120, 640).renderOrder = -4;
  at(new THREE.Mesh(new THREE.CircleGeometry(44, 40), basic({ color: 0xfff0b0 })), -.42, 120, 630);
  const ridge = (r, base, amp, color, sd) => { const s = new THREE.Shape(); s.moveTo(-1100, -40); for (let x = -1100; x <= 1100; x += 40) s.lineTo(x, base + amp * (Math.sin(x * .011 + sd) + .6 * Math.sin(x * .027 + sd * 2))); s.lineTo(1100, -40); for (const az of [0, E, -E, Math.PI]) at(new THREE.Mesh(new THREE.ShapeGeometry(s), basic({ color, side: THREE.DoubleSide })), az, 0, r).renderOrder = -2; };
  const f = new THREE.Shape(); [[-190, -20], [-60, 82], [-30, 122], [30, 122], [60, 82], [190, -20]].forEach((p, i) => i ? f.lineTo(...p) : f.moveTo(...p)); at(new THREE.Mesh(new THREE.ShapeGeometry(f), basic({ color: 0x9a5c86 })), .5, 0, 620);
  const sn = new THREE.Shape(); [[-52, 92], [-30, 122], [30, 122], [52, 92], [30, 98], [14, 88], [-6, 99], [-26, 87]].forEach((p, i) => i ? sn.lineTo(...p) : sn.moveTo(...p)); at(new THREE.Mesh(new THREE.ShapeGeometry(sn), basic({ color: 0xffd9c4 })), .5, 0, 618);
  ridge(560, 26, 13, 0xb8627c, 1); 
  for (const [az, y, w] of [[-.9, 190, 170], [.1, 235, 210], [.95, 175, 150], [1.7, 220, 190], [-1.8, 200, 160], [2.7, 210, 200]]) for (let i = 0; i < 4; i++) { const m = at(new THREE.Mesh(new THREE.CircleGeometry(1, 20), basic({ color: i % 2 ? 0xffb38a : 0xf48f7c, transparent: true, opacity: .75 })), az + i * .06, y + (i % 3) * 7, 600); m.scale.set(w * (.32 + .1 * (i % 3)), 9 + 3 * (i % 2), 1); }
}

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
const ramp = new THREE.DataTexture(new Uint8Array([105, 105, 205, 255]), 4, 1, THREE.LuminanceFormat); ramp.minFilter = ramp.magFilter = THREE.NearestFilter; // 影の境目がくっきりした塗り
 ramp.needsUpdate = true;
const MAT = {
  body: new THREE.MeshToonMaterial({ vertexColors: true, skinning: true, gradientMap: ramp }),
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
const hero = person('hero'), ghost = person('hero', { ghost: true });
ghost.g.visible = false; detail(ghost, false);
// 通行人: 時刻だけで動きが決まる
const teacher = person('teacher', { s: 1.1 });
const MOB = [{ c: teacher, x: 0, n: 44, ax: 4.2, w: 1.0, p: 0, teacher: true }];
const WALKERS = [['woman', .95, 'R'], ['salaryman', 1.03, 'L'], ['granny', .88, 'R', .2], ['girl', .92, 'R'], ['uncle', .98, '', .06]];
[[66, 155, 3], [72, 157, 3.4], [82, 154.5, 2.4], [91, 156, 3.8], [97, 158, 2.6], [104, 155.4, 3], [110, 157, 3.6], [121, 155, 3]].forEach(([x, n, a], i) => { const [m, s, carry, stoop = 0] = WALKERS[i % 5]; MOB.push({ c: person(m, { s, carry, stoop }), x, n, an: a, w: .55 + (i % 3) * .14, p: i * 1.9 }); });
const mobPos = (m, t) => { const a = t * m.w + m.p; return [m.x + (m.ax || 0) * Math.sin(a), m.n + (m.an || 0) * Math.sin(a), (m.ax || 0) * Math.cos(a), (m.an || 0) * Math.cos(a)]; };
const CARS = [[272.9, 1, 12, 40, 0xe8343f], [280, -1, 10, 90, 0x2f6f8f], [280, -1, 10, 190, 0xf3ead9], [272.9, 1, 12, 170, 0xffd23f], [243.8, -1, 11, 60, 0x4a6b3a], [238.6, 1, 11, 150, 0xf3ead9]].map(([n, d, v, p, c]) => {
  const g = new THREE.Group(), add = (w, h, l, x, y, z, m) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, l), m); o.position.set(x, y, z); o.castShadow = true; g.add(o); };
  add(4.2, .75, 1.85, 0, .72, 0, lam(c)); add(2.4, .65, 1.65, -.2, 1.4, 0, lam(0x3d3a55)); for (const x of [-1.35, 1.35]) add(.65, .62, 1.95, x, .32, 0, lam(0x2b2733)); for (const z of [-.6, .6]) { add(.1, .2, .35, 2.1, .8, z, new THREE.MeshBasicMaterial({ color: 0xfff3c0 })); add(.1, .2, .35, -2.1, .8, z, new THREE.MeshBasicMaterial({ color: 0xff3a3a })); }
  g.rotation.y = d > 0 ? 0 : Math.PI; scene.add(g); return { n, d, v, p, g };
});
const carX = (c, t) => { const u = (((c.v * t + c.p) % 300) + 300) % 300; return c.d > 0 ? -20 + u : 280 - u; };
const CANS = [[0, 1, 96], [26, 2.2, 110], [106, 1, 156], [86, 1, 199], [134, 1, 214], [135.6, 1, 263], [128, 3.8, 299], [100, 1, 260]].map(([x, y, n]) => {
  const g = new THREE.Group(), m = new THREE.Mesh(new THREE.CylinderGeometry(.24, .24, .7, 14), lam(0x31c4d6, { emissive: 0x126a78 })), b = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, .22, 14), new THREE.MeshBasicMaterial({ color: 0xffd23f })), h = new THREE.Mesh(new THREE.TorusGeometry(.6, .04, 6, 24), new THREE.MeshBasicMaterial({ color: 0xfff6e8 })); g.add(m, b, h); g.position.set(x, y, -n); scene.add(g); return { x, y, n, g, got: false };
});
// 土けむり
const puffs = [...Array(26)].map(() => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(.2, 0), new THREE.MeshBasicMaterial({ color: 0xffe9cf, transparent: true })); m.visible = false; scene.add(m); return { m, t: 0, vx: 0, vz: 0 }; }); let pi = 0;
function puff(k = 1) { for (let i = 0; i < k; i++) { const p = puffs[pi++ % puffs.length]; p.t = .5; p.m.visible = true; p.m.position.set(P.x + (Math.random() - .5) * .5, P.y + .1, -P.n + (Math.random() - .5) * .5); p.vx = (Math.random() - .5) * 2; p.vz = (Math.random() - .5) * 2; } }

/* ============ 音 ============ */
let ac = null, master = null, muted = false, bgm = 0, beat = 0;
function audioOn() { try { if (!ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); master = ac.createGain(); master.gain.value = muted ? 0 : .5; master.connect(ac.destination); } ac.resume(); } catch (e) { ac = null; } }
function tone(f, len, type = 'square', vol = .12, at = 0, to = f) { if (!ac) return; const t = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(to, t + len); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0008, t + len); o.connect(g).connect(master); o.start(t); o.stop(t + len); }
function noise(len, vol, freq, at = 0) { if (!ac) return; const b = ac.createBuffer(1, ac.sampleRate * len, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length); const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq; g.gain.value = vol; s.connect(f).connect(g).connect(master); s.start(ac.currentTime + at); }
const SND = { jump: () => tone(300, .16, 'triangle', .22, 0, 620), slide: () => noise(.4, .4, 900), step: () => noise(.05, .16, 420), land: () => noise(.1, .3, 260), can: () => [784, 988, 1319].forEach((f, i) => tone(f, .14, 'square', .08, i * .06)), hit: () => { tone(190, .3, 'sawtooth', .18, 0, 70); noise(.2, .4, 300); }, splash: () => noise(.7, .6, 700), split: () => [660, 880].forEach((f, i) => tone(f, .18, 'triangle', .18, i * .09)), bell: () => tone(1050, .22, 'triangle', .1), goal: () => [523, 659, 784, 1047, 784, 1047].forEach((f, i) => tone(f, .32, 'triangle', .22, i * .12)), chime: () => [659, 523, 587, 392].forEach((f, i) => tone(f, 1, 'sine', .22, i * .45)) };
function music() { // 軽い追い立て曲
  if (!ac || state !== 'run') { bgm = 0; return; } if (bgm < ac.currentTime) bgm = ac.currentTime + .05;
  while (bgm < ac.currentTime + .25) { const at = bgm - ac.currentTime, i = beat++ % 64, ch = [[220, 262, 330], [175, 220, 262], [262, 330, 392], [196, 247, 294]][i >> 4]; if (i % 4 === 0) tone(ch[0] / 2, .2, 'triangle', .2, at); if (i % 4 === 2) noise(.04, .13, 5000, at); tone(ch[[0, 1, 2, 1][i % 4]] * 2, .1, 'square', .022, at); const m = [0, , 2, , 1, , 2, 2, , 1, , 0, , 2, 1, ,][i % 16]; if (m !== undefined) tone(ch[m] * 2, .2, 'triangle', .075, at); bgm += .092; }
}

/* ============ 状態と記録 ============ */
const KEY = 'kitaku-rta-1'; let rec = null;
try { rec = JSON.parse(localStorage.getItem(KEY)); if (!rec || !(rec.time > 0) || !Array.isArray(rec.splits) || !Array.isArray(rec.path)) rec = null; } catch (e) { rec = null; }
const fmt = t => { const m = Math.floor(t / 60), s = (t % 60).toFixed(2); return m ? `${m}:${s.padStart(5, '0')}` : s; };
const cut = t => Math.floor(t * 100 + 1e-6) / 100;
const diff = d => (d < 0 ? '−' : '+') + Math.abs(d).toFixed(2);
const RANKS = [[32, '帰宅神'], [37, '帰宅部のエース'], [45, '帰宅部の正部員'], [60, '見習い帰宅部'], [1e9, '寄り道の常習犯']];
let state = 'title', T = 0, count = 0, splits = [], path = [], tags = {}, yaw = 0, pitch = .3, look = 0, shake = 0, prevRec = null;
const P = {}; const input = { x: 0, y: 0, jump: 0, slide: 0 };
function reset() {
  Object.assign(P, { x: 0, n: 0, y: 0, vx: 0, vn: 0, vy: 0, ground: true, air: 0, slideT: 0, slideCd: 0, boost: 0, stun: 0, fall: 0, grace: 0, face: 0, vis: 0, safe: [0, 0], step: 0 });
  T = 0; splits = []; path = []; tags = {}; yaw = 0; pitch = .3; look = 0; input.jump = input.slide = 0; CANS.forEach(c => { c.got = false; c.g.visible = true; }); camD = 5.6; drawSplits();
}

/* ============ 動き ============ */
const RAD = .34, H = 1.65, HS = .8;
const over = (s, x, n) => x + RAD > s.x0 && x - RAD < s.x1 && n + RAD > s.n0 && n - RAD < s.n1;
const blocked = (x, n, y, h) => solids.find(s => over(s, x, n) && y < s.y1 - .001 && y + h > s.y0);
const free = (x, n) => canStand(x - RAD, n - RAD) && canStand(x + RAD, n - RAD) && canStand(x - RAD, n + RAD) && canStand(x + RAD, n + RAD);
function support(x, n, y) { let b = (n - .1 > RIVER[0] && n + .1 < RIVER[1]) ? -9 : 0; for (const s of solids) if (s.y1 <= y + .02 && s.y1 > b && over(s, x, n)) b = s.y1; return b; }
function stumble(t, msg, back) { P.stun = t; P.fall = t; P.vx = back[0]; P.vn = back[1]; P.slideT = 0; P.boost = 0; P.grace = t + 1.2; shake = .35; SND.hit(); toast(msg); }
function slideAxis(ax, d) {
  const h = P.slideT > 0 ? HS : H, x = P.x + (ax === 'x' ? d : 0), n = P.n + (ax === 'n' ? d : 0);
  if (!free(x, n)) { P[ax === 'x' ? 'vx' : 'vn'] = 0; return; }
  if (ax === 'n' && P.y < 3 && x > 127 && trainClock(T) < TRAIN.shut) for (const [a, dir] of [[220.6, 1], [233.4, -1]]) if ((P.n - a) * dir <= 0 && (n - a) * dir > 0) { P.vn = 0; if (!P.told) { P.told = true; toast('踏切が開くのを待て'); } return; }
  const s = blocked(x, n, P.y, h);
  if (s) {
    if (s.y1 - P.y <= .56 && (P.ground || P.vy < 0) && !blocked(x, n, s.y1, h)) { P.y = s.y1; P.vy = 0; P.ground = true; }
    else { P[ax === 'x' ? 'vx' : 'vn'] = 0; return; }
  }
  P.x = x; P.n = n;
}
function step(dt) {
  T += dt;
  for (const k of ['slideCd', 'boost', 'stun', 'fall', 'grace']) P[k] = Math.max(0, P[k] - dt);
  input.jump = Math.max(0, input.jump - dt); input.slide = Math.max(0, input.slide - dt);
  let ix = input.x, iy = input.y; const il = Math.hypot(ix, iy); if (il > 1) { ix /= il; iy /= il; }
  if (P.stun > 0) ix = iy = 0;
  const sy = Math.sin(yaw), cy = Math.cos(yaw), wx = sy * iy + cy * ix, wn = cy * iy - sy * ix, wl = Math.hypot(wx, wn), sp = Math.hypot(P.vx, P.vn), top = P.boost > 0 ? 14.5 : 11;
  if (input.slide && P.ground && P.slideCd <= 0 && sp > 5 && P.stun <= 0) { input.slide = 0; P.slideT = .62; P.slideCd = .95; const k = Math.max(sp, Math.min(sp + 4, top + 4)) / sp; P.vx *= k; P.vn *= k; SND.slide(); puff(5); }
  const s2 = Math.hypot(P.vx, P.vn);
  let tx = 0, tn = 0, acc = P.ground ? 34 : 3;
  if (P.slideT > 0) { const t = Math.max(5, s2 - 5 * dt); if (wl > .1) { const m = 1 / wl; tx = wx * m * t; tn = wn * m * t; } else { tx = P.vx / (s2 || 1) * t; tn = P.vn / (s2 || 1) * t; } acc = 16; }
  else if (wl > .05) { const t = Math.max(top * wl, s2 - (P.ground ? 7 : 1.2) * dt); tx = wx / wl * t; tn = wn / wl * t; acc = P.ground ? 52 : 26; }
  const dx = tx - P.vx, dn = tn - P.vn, dl = Math.hypot(dx, dn), k = dl > 0 ? Math.min(1, acc * dt / dl) : 0; P.vx += dx * k; P.vn += dn * k;
  if (P.slideT > 0) { P.slideT -= dt; if (P.slideT <= 0) { if (blocked(P.x, P.n, P.y, H)) P.slideT = .03; else P.slideT = 0; } }
  P.air = P.ground ? 0 : P.air + dt;
  if (input.jump && P.air < .1 && P.stun <= 0 && !(P.slideT > 0 && blocked(P.x, P.n, P.y, H))) { input.jump = 0; P.vy = 8.3; P.ground = false; P.air = 1; P.slideT = 0; SND.jump(); puff(3); }
  slideAxis('x', P.vx * dt); slideAxis('n', P.vn * dt);
  const was = P.ground, py = P.y; P.vy -= (P.vy > 0 ? 21 : 25) * dt; let ny = P.y + P.vy * dt; const sup = support(P.x, P.n, py);
  if (P.vy <= 0 && (ny <= sup || (was && py - sup < .56))) { if (!was) { if (P.vy < -4) { SND.land(); puff(3); } } P.y = sup; P.vy = 0; P.ground = true; }
  else { const b = P.vy > 0 && blocked(P.x, P.n, ny, P.slideT > 0 ? HS : H); if (b) { P.vy = 0; ny = py; } P.y = ny; P.ground = false; }
  if (P.ground && (P.n < RIVER[0] - .6 || P.n > RIVER[1] + .6 || (P.x > BRIDGE[0] && P.x < BRIDGE[1]))) P.safe = [P.x, P.n];
  if (P.y < -.95) { SND.splash(); const [sx, sn] = P.safe; Object.assign(P, { x: sx, n: sn, y: 0, vx: 0, vn: 0, vy: 0, ground: true, stun: 1.3, grace: 2 }); toast('ドボン！'); shake = .2; }
  if (Math.hypot(P.vx, P.vn) > .5) P.face += wrap(Math.atan2(P.vx, P.vn) - P.face) * (1 - Math.exp(-16 * dt));
  if (P.ground && P.slideT <= 0) { P.step += Math.hypot(P.vx, P.vn) * dt; if (P.step > 2.7) { P.step = 0; SND.step(); if (P.boost > 0) puff(1); } }
  // ぶつかる相手
  if (P.grace <= 0) {
    for (const m of MOB) { const [x, n] = mobPos(m, T); const ddx = P.x - x, ddn = P.n - n, d = Math.hypot(ddx, ddn); if (d < .72 && P.y < 1.5) { if (m.teacher) stumble(1.1, '「こら、走るな！」', [ddx / d * 4, ddn / d * 4]); else { P.vx *= .3; P.vn *= .3; P.slideT = 0; P.grace = .9; shake = .12; SND.land(); toast('すみません！'); } break; } }
    for (const c of CARS) { const x = carX(c, T); if (Math.abs(P.x - x) < 2.4 && Math.abs(P.n - c.n) < 1.25 && P.y < 1.75) { if (P.vy < 0 && P.y > .9) { P.vy = 9.5; SND.jump(); toast('屋根ジャンプ！'); } else stumble(1.3, '車に注意！', [c.d * 7, (Math.sign(P.n - c.n) || 1) * 5]); break; } }
  }
  const tx0 = trainX(T); if (tx0 !== null && P.n > 222.6 && P.n < 231.6 && P.y < 3.5 && P.x > tx0 - 9 && P.x < tx0 + 66) { Object.assign(P, { x: 134, n: 218, y: 0, vx: 0, vn: 0, vy: 0, stun: 1.6 }); toast('線路から離れろ！'); SND.hit(); }
  for (const c of CANS) if (!c.got && Math.hypot(P.x - c.x, P.n - c.n) < 1.15 && Math.abs(P.y + .8 - c.y) < 1.4) { c.got = true; c.g.visible = false; P.boost = 3.6; SND.can(); toast('元気、注入！'); }
  if (P.n > 105 && P.n < 145 && P.x > 10) tags.park = 1; if (P.x < 89 && P.n > 190 && P.n < 230) tags.over = 1; if (P.x > 127 && P.n > 224 && P.n < 231) tags.cross = 1; if (P.n > 258 && P.n < 262) tags[P.x < 105 ? 'bridge' : 'stone'] = 1; if (P.n > 290 && P.n < 312 && P.x < 146) tags.lot = 1;
  if (path.length <= T * 10) path.push([+P.x.toFixed(2), +P.y.toFixed(2), +P.n.toFixed(2), +P.face.toFixed(2)]);
  if (SPLITS[splits.length][1](P.n)) { const i = splits.push(cut(T)) - 1; if (i === SPLITS.length - 1) return finish(); SND.split(); drawSplits(); const d = rec && splits[i] - rec.splits[i]; toast(`${SPLITS[i][0]}通過` + (rec ? `　${diff(d)}` : '')); }
  if (Math.floor(T * 2.4) !== Math.floor((T - dt) * 2.4) && trainClock(T) < TRAIN.shut && Math.hypot(P.x - 134, P.n - 226) < 75) SND.bell();
}
function trainX(t) { const c = trainClock(t); return c > 2.6 && c < 7.6 ? 330 - (c - 2.6) * 90 : null; }
function finish() {
  state = 'end'; const total = splits[4]; prevRec = rec; const best = !rec || total < rec.time;
  if (best) { rec = { time: total, splits: [...splits], path }; try { localStorage.setItem(KEY, JSON.stringify(rec)); } catch (e) { /* 保存できない環境でも遊べる */ } }
  SND.goal(); if (document.pointerLockElement) document.exitPointerLock();
  const ri = RANKS.findIndex(r => total < r[0]);
  $('rank').textContent = `ただいま！ ${RANKS[ri][1]}`; $('total').textContent = fmt(total);
  $('note').textContent = (best ? (prevRec ? `自己ベスト更新！ ${(prevRec.time - total).toFixed(2)}秒短縮。` : '初めての帰宅記録。') : `自己ベストまで、あと${(total - prevRec.time).toFixed(2)}秒。`) + (ri ? `${RANKS[ri - 1][0]}秒を切ると「${RANKS[ri - 1][1]}」。` : '');
  $('table').innerHTML = SPLITS.map(([n], i) => { const seg = splits[i] - (splits[i - 1] || 0), d = prevRec ? seg - (prevRec.splits[i] - (prevRec.splits[i - 1] || 0)) : null; return `<tr><td>${n}</td><td>${seg.toFixed(2)}秒</td><td class="${d <= 0 ? 'up' : 'down'}">${d === null ? '' : diff(d)}</td></tr>`; }).join('');
  $('route').textContent = '通った道：' + [tags.park ? '公園の近道' : '通学路', tags.over ? '路地裏の歩道橋' : '踏切', tags.stone ? '飛び石' : '橋', tags.lot ? '空き地' : '表通り'].join(' → ');
  setTimeout(() => { if (state === 'end') { $('hud').hidden = true; $('end').hidden = false; $('bAgain').focus(); } }, 1500);
}

/* ============ 表示 ============ */
let toastT = 0; function toast(s, len = 1.1) { $('toast').textContent = s; $('toast').classList.add('on'); toastT = len; }
function drawSplits() { $('splits').innerHTML = SPLITS.map(([n], i) => { const s = splits[i], b = rec && rec.splits[i], d = s !== undefined && b ? s - b : null; return `<li class="${s !== undefined ? 'done' : i === splits.length ? 'now' : ''}"><span>${n}</span><i class="${d <= 0 ? 'up' : 'down'}">${d === null ? '' : diff(d)}</i><b>${s !== undefined ? fmt(s) : b ? fmt(b) : '—'}</b></li>`; }).join(''); }
function showBest() { $('best').textContent = rec ? `自己ベスト ${fmt(rec.time)}。青い影が、その時の自分。` : ''; }
const mapBase = document.createElement('canvas'); mapBase.width = 520; mapBase.height = 1000; const MX = x => (x + 50) * 2, MN = n => (360 - n) * 2 + 60;
{ const g = mapBase.getContext('2d'); g.fillStyle = '#5b3f6e'; g.fillRect(0, 0, 520, 1000); g.fillStyle = '#7d9fd0'; g.fillRect(0, MN(268), 520, 32); g.fillStyle = '#ffe9cf'; for (const k in WALK) { if (k === 'river') continue; const r = WALK[k]; g.fillStyle = k === 'park' || k === 'lot' ? '#c3cf83' : '#ffe9cf'; g.fillRect(MX(r[0]), MN(r[3]), (r[1] - r[0]) * 2, (r[3] - r[2]) * 2); } g.fillStyle = '#7d9fd0'; g.fillRect(0, MN(268), 520, 32); g.fillStyle = '#e8343f'; g.fillRect(MX(96), MN(269), 16, 36); g.fillStyle = '#8a7a80'; STONES.forEach(s => g.fillRect(MX(s[0]), MN(s[3]), 6, 6)); g.fillStyle = '#2a1c46'; g.fillRect(0, MN(227.5), 520, 2); g.fillRect(0, MN(225), 520, 2); }
const mg = $('map').getContext('2d');
function drawMap() {
  const z = 1.45, S = 264; mg.fillStyle = '#5b3f6e'; mg.fillRect(0, 0, S, S); mg.save(); mg.translate(S / 2, S / 2); mg.scale(z, z); mg.drawImage(mapBase, -MX(P.x), -MN(P.n)); mg.restore();
  let hx = (155 - P.x) * 2 * z, hy = -(326 - P.n) * 2 * z; const d = Math.hypot(hx, hy), m = S / 2 - 20; if (d > m) { hx *= m / d; hy *= m / d; } mg.fillStyle = '#e8343f'; mg.beginPath(); mg.arc(S / 2 + hx, S / 2 + hy, 14, 0, 7); mg.fill(); mg.fillStyle = '#fff'; mg.font = '800 17px sans-serif'; mg.textAlign = 'center'; mg.textBaseline = 'middle'; mg.fillText('家', S / 2 + hx, S / 2 + hy + 1);
  mg.save(); mg.translate(S / 2, S / 2); mg.rotate(P.face); mg.fillStyle = '#2a1c46'; mg.beginPath(); mg.moveTo(0, -15); mg.lineTo(10, 11); mg.lineTo(0, 5); mg.lineTo(-10, 11); mg.fill(); mg.restore();
}
let camD = 5.6; const camP = new THREE.Vector3(), camL = new THREE.Vector3();
function placeCamera(dt, now) {
  if (state === 'title') { const a = Math.sin(now * .12) * .3; camera.position.set(2.2 + a, 1.25, 3.6); camera.lookAt(-.9, 2.5, -12); camera.fov = 62; camera.updateProjectionMatrix(); return; }
  if (state === 'end') { camP.set(P.x + Math.sin(now * .5) * 2.2, P.y + 1.9, -P.n + 4.6); camera.position.lerp(camP, 1 - Math.exp(-3 * dt)); camera.lookAt(P.x, P.y + 1.3, -P.n); return; }
  const fx = Math.sin(yaw), fn = Math.cos(yaw), cp = Math.cos(pitch), spd = Math.hypot(P.vx, P.vn), want = 5.4 + clamp(spd - 11, 0, 6) * .12, ty = P.vis + 1.55;
  let d = want; for (let q = .6; q < want; q += .3) { const x = P.x - fx * cp * q, n = P.n - fn * cp * q, y = ty + Math.sin(pitch) * q; if (camSolids.some(s => x > s.x0 - .25 && x < s.x1 + .25 && n > s.n0 - .25 && n < s.n1 + .25 && y < s.y1)) { d = Math.max(1.4, q - .3); break; } }
  camD += (d - camD) * (1 - Math.exp(-(d < camD ? 20 : 4) * dt)); shake = Math.max(0, shake - dt); const j = shake * .5;
  camera.position.set(P.x - fx * cp * camD + (Math.random() - .5) * j, Math.max(.4, ty + Math.sin(pitch) * camD + (Math.random() - .5) * j), -(P.n - fn * cp * camD)); camL.set(P.x + fx * 2, ty - .1, -(P.n + fn * 2)); camera.lookAt(camL);
  const f = (innerWidth < innerHeight ? 76 : 66) + clamp(spd - 9, 0, 9) * 1.6; camera.fov += (f - camera.fov) * (1 - Math.exp(-6 * dt)); camera.updateProjectionMatrix();
}
function world(dt, now) {
  const t = state === 'title' ? now : T;
  P.vis += (P.y - P.vis) * (1 - Math.exp(-(P.ground ? 18 : 60) * dt)); hero.g.position.set(P.x, P.vis, -P.n); hero.g.rotation.y = -P.face;
  if (state === 'title') { hero.g.position.set(innerWidth > innerHeight ? 2.25 : 1.55, 0, .3); hero.g.rotation.y = 2.75; }
  pose(hero, state === 'run' ? Math.hypot(P.vx, P.vn) : 0, dt, state === 'end' ? 'cheer' : P.fall > .25 ? 'fall' : P.slideT > 0 ? 'slide' : !P.ground && P.air > .06 && state === 'run' ? 'air' : 'run', now);
  for (const m of MOB) { const [x, n, vx, vn] = mobPos(m, t); m.c.g.position.set(x, 0, -n); const d = Math.hypot(camera.position.x - x, camera.position.z + n), v = Math.hypot(vx, vn) * m.w; m.c.g.visible = d < 110; m.c.line.visible = d < 24; detail(m.c, d < 12); m.c.mesh.castShadow = d < 40; if (d >= 110) continue; m.face = m.face === undefined ? Math.atan2(vx, vn) : m.face + wrap(Math.atan2(vx, vn) - m.face) * Math.min(1, dt * 7); m.c.g.rotation.y = -m.face; pose(m.c, v, dt, 'run', t + m.p); }
  for (const c of CARS) c.g.position.set(carX(c, t), 0, -c.n);
  const tx = trainX(t); train.visible = tx !== null; if (tx !== null) train.position.set(tx, 0, -225.2);
  const shut = trainClock(t) < TRAIN.shut; for (const [g, s] of bars) g.rotation.z += ((shut ? 0 : s * 1.4) - g.rotation.z) * Math.min(1, dt * 5); for (const [m, d] of lamps) m.material.color.set(shut && (Math.floor(t * 2.4) % 2 === 0) === (d > 0) ? 0xff2a3a : 0x501820);
  for (const c of CANS) { c.g.rotation.y = now * 2.4; c.g.position.y = c.y + Math.sin(now * 3 + c.x) * .12; }
  for (const p of puffs) if (p.t > 0) { p.t -= dt; p.m.position.x += p.vx * dt; p.m.position.z += p.vz * dt; p.m.position.y += dt; p.m.scale.setScalar(1.8 - p.t * 2); p.m.material.opacity = Math.max(0, p.t * 1.4); if (p.t <= 0) p.m.visible = false; }
  const gp = rec && state !== 'end' && state !== 'title' ? rec.path : null; ghost.g.visible = !!gp && T > .15;
  if (gp) { const i = Math.min(gp.length - 1, Math.floor(T * 10)), a = gp[i], b = gp[Math.min(gp.length - 1, i + 1)], f = clamp(T * 10 - i, 0, 1); ghost.g.position.set(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, -(a[2] + (b[2] - a[2]) * f)); ghost.g.rotation.y = -a[3]; pose(ghost, Math.hypot(b[0] - a[0], b[2] - a[2]) * 10, dt); if (Math.hypot(ghost.g.position.x - P.x, -ghost.g.position.z - P.n) < 1.6) ghost.g.visible = false; }
  goal.material.opacity = .26 + Math.sin(now * 3) * .08;
  const cx = state === 'title' ? 0 : P.x, cz = state === 'title' ? 0 : -P.n; sun.target.position.set(cx, 0, cz); sun.position.set(cx + SUN.x * 80, SUN.y * 80, cz + SUN.z * 80); sky.position.set(camera.position.x, 0, camera.position.z);
}
const WORDS = ['きりーつ', 'れい', 'さようなら！']; let word = -1;
function begin() { audioOn(); reset(); P.vis = 0; P.told = false; state = 'count'; count = 0; word = -1; $('title').hidden = $('end').hidden = $('pause').hidden = true; $('hud').hidden = false; canvas.focus({ preventScroll: true }); SND.chime(); }
function pause(on) { if (on && state === 'run') { state = 'pause'; $('pause').hidden = false; $('bResume').focus(); if (document.pointerLockElement) document.exitPointerLock(); } else if (!on && state === 'pause') { state = 'run'; $('pause').hidden = true; canvas.focus({ preventScroll: true }); } }
function toTitle() { reset(); state = 'title'; $('end').hidden = $('hud').hidden = true; $('title').hidden = false; showBest(); }

const STEP = 1 / 120; let last = performance.now(), acc = 0, frames = 0, slow = 0, ratio = Math.min(devicePixelRatio || 1, coarse ? 1.6 : 2);
function resize() { renderer.setPixelRatio(ratio); renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();
function frame(ms) {
  requestAnimationFrame(frame); const dt = Math.min(.05, Math.max(0, (ms - last) / 1000)); last = ms; const now = ms / 1000;
  // 重い端末では画質を下げて速さを保つ
  slow += dt > .026 ? 1 : 0; if (++frames >= 90) { if (slow > 45 && ratio > .8) { ratio = Math.max(.75, ratio * .8); resize(); } frames = slow = 0; }
  readKeys();
  if (state === 'count') { count += dt; const w = Math.floor(count / .65); if (w !== word && w < 3) { word = w; toast(WORDS[w], w === 2 ? .8 : 1); } if (w >= 2) { state = 'run'; acc = 0; } }
  if (state === 'run') {
    acc += dt; while (acc >= STEP && state === 'run') { step(STEP); acc -= STEP; }
    look = Math.max(0, look - dt); const sp = Math.hypot(P.vx, P.vn);
    if (sp > 2 && !look) { const d = wrap(Math.atan2(P.vx, P.vn) - yaw), back = Math.abs(d) > 2.3; yaw += d * (1 - Math.exp(-(back ? .4 : 2.6) * dt)); pitch += (.3 - pitch) * (1 - Math.exp(-1.2 * dt)); }
    $('time').textContent = fmt(T); $('kmh').textContent = `時速${Math.round(sp * 3.6)}キロ`; $('bar').firstChild.style.width = clamp(sp / 18.5 * 100, 0, 100) + '%';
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
for (const id of ['bStart', 'bAgain', 'bRetry', 'bRetry2']) $(id).addEventListener('click', begin);
$('bPause').addEventListener('click', () => pause(true)); $('bResume').addEventListener('click', () => pause(false)); $('bHome').addEventListener('click', toTitle);
$('bSound').addEventListener('click', () => { muted = !muted; $('bSound').textContent = muted ? '音：なし' : '音：あり'; audioOn(); if (master) master.gain.value = muted ? 0 : .5; });

reset(); showBest(); requestAnimationFrame(frame);
window.__kitaku = { scene, camera, renderer, person, pose, hero, P, input, step, begin, reset, get T() { return T; }, get state() { return state; }, set state(v) { state = v; }, set yaw(v) { yaw = v; }, get splits() { return splits; }, get tags() { return tags; } }; // 動作確認用
}
