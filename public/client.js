// ABYSS RAID クライアント
(() => {
'use strict';
const $ = id => document.getElementById(id);
const canvas = $('game');
const ctx = canvas.getContext('2d');
const TAU = Math.PI * 2;

let ws = null;
let cfg = null;
let myId = null;
let room = null;          // 最新のルーム情報
let snap = null;          // 最新のスナップショット
let serverOffset = null;  // serverTime - clientTime
let lastScene = null;     // 'clear' | 'wipe' | null
const projs = new Map();
const floats = [];        // ダメージ数字・爆発エフェクト
const display = new Map(); // id -> {x,y} 補間表示用
let bossDisp = null;
let shakeAmt = 0;
let hurtFlash = 0;

// ---------- ローカルプレイヤー ----------
const me = { x: 800, y: 780, a: 0, dashT: 0, dashCd: 0, dvx: 0, dvy: 0, pendingDash: false };
const keys = new Set();
let mouse = { x: 0, y: 0, down: false };
let autoFire = false;

// ---------- 接続 ----------
function connect(onOpen) {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(`${proto}://${location.host}`);
  ws.onopen = onOpen;
  ws.onmessage = e => handle(JSON.parse(e.data));
  ws.onclose = () => {
    showScreen('title');
    $('titleErr').textContent = 'サーバーとの接続が切れました';
    room = null; snap = null; myId = null;
  };
}
function send(m) { if (ws && ws.readyState === 1) ws.send(JSON.stringify(m)); }

function playerName() {
  const n = $('name').value.trim() || 'Player';
  localStorage.setItem('raidName', n);
  return n;
}
$('name').value = localStorage.getItem('raidName') || '';
$('btnCreate').onclick = () => connect(() => send({ t: 'create', name: playerName() }));
$('btnJoin').onclick = () => {
  const code = $('joinCode').value.trim().toUpperCase();
  if (code.length !== 4) { $('titleErr').textContent = '4文字のコードを入力してください'; return; }
  connect(() => send({ t: 'join', code, name: playerName() }));
};
$('joinCode').addEventListener('keydown', e => { if (e.key === 'Enter') $('btnJoin').click(); });
const urlCode = new URLSearchParams(location.search).get('room');
if (urlCode) $('joinCode').value = urlCode.toUpperCase();

$('btnStart').onclick = () => send({ t: 'start' });
$('diff').onchange = () => send({ t: 'diff', v: $('diff').value });
$('btnReady').onclick = () => send({ t: 'ready' });

// ---------- メッセージ処理 ----------
function handle(m) {
  switch (m.t) {
    case 'error': $('titleErr').textContent = m.text; ws.onclose = null; ws.close(); break;
    case 'welcome':
      myId = m.id; cfg = m.cfg;
      history.replaceState(null, '', `?room=${m.code}`);
      $('diff').innerHTML = Object.entries(cfg.DIFFICULTY).map(([k, d]) => `<option value="${k}">${d.name}</option>`).join('');
      break;
    case 'room': room = m; onRoom(); break;
    case 's': onSnap(m); break;
    case 'timer': if (room) { room.timer = m.v; $('shopTimer').textContent = m.v; } break;
    case 'phase': {
      lastScene = null;
      projs.clear();
      const pos = m.positions.find(p => p[0] === myId);
      if (pos) { me.x = pos[1]; me.y = pos[2]; }
      me.dashT = 0; me.dashCd = 0;
      banner(m.name, cfg.PHASES[m.phase].color);
      break;
    }
    case 'clear': {
      lastScene = 'clear';
      const rows = m.results.map(r => `<tr><td>${esc(r.name)}</td><td>${r.dmg.toLocaleString()}</td><td style="color:#ffd166">+${r.gold} G</td><td class="sub">${r.notes.join(' / ')}</td></tr>`).join('');
      showOverlay(`<div class="result"><div class="big" style="color:#80ed99">${esc(cfg.PHASES[m.phase].name)} 突破！</div>
        <table><tr><th>名前</th><th>与ダメージ</th><th>獲得</th><th>内訳</th></tr>${rows}</table>
        <p class="sub">まもなく強化ショップへ…</p></div>`);
      break;
    }
    case 'wipe':
      lastScene = 'wipe';
      showOverlay(`<div class="result"><div class="big" style="color:#ff4d6d">全滅…</div>
        <p style="text-align:center">装備を見直して ${esc(cfg.PHASES[m.phase].name)} に再挑戦しよう</p></div>`);
      break;
    case 'victory': {
      lastScene = 'victory';
      const ps = room ? room.players : [];
      const rows = ps.map(p => `<tr><td style="color:${p.color}">${esc(p.name)}</td><td>${Math.round(p.stats.dmg).toLocaleString()}</td><td>${p.stats.downs}</td><td>${p.stats.revives}</td></tr>`).join('');
      const isHost = room && room.host === myId;
      showOverlay(`<div class="result"><div class="big" style="color:#ffd166">討伐成功！</div>
        <p style="text-align:center">${esc(cfg.BOSS.name)} を打ち倒した<br>
        タイム ${fmtTime(m.time)} ／ 全滅回数 ${m.wipes}</p>
        <table><tr><th>名前</th><th>総ダメージ</th><th>ダウン</th><th>蘇生</th></tr>${rows}</table>
        ${isHost ? '<button class="primary" id="btnLobby">ロビーに戻る</button>' : '<p class="sub">ホストがロビーに戻るのを待っています</p>'}</div>`);
      const b = $('btnLobby');
      if (b) b.onclick = () => send({ t: 'lobby' });
      break;
    }
  }
}

function onRoom() {
  const st = room.state;
  if (st === 'lobby') {
    lastScene = null;
    showScreen('lobby');
    $('lobbyCode').textContent = room.code;
    $('lobbyPlayers').innerHTML = room.players.map(p =>
      `<li style="border-color:${p.color}">${esc(p.name)}${p.id === room.host ? ' 👑' : ''}${p.id === myId ? '（あなた）' : ''}</li>`).join('');
    const host = room.host === myId;
    $('btnStart').classList.toggle('hidden', !host);
    $('lobbyWait').classList.toggle('hidden', host);
    $('diff').disabled = !host;
    $('diff').value = room.difficulty;
  } else if (st === 'shop') {
    showScreen('shop');
    renderShop();
  } else if (st === 'fight') {
    showScreen(null);
  } else if (st === 'wipe') {
    showScreen(null);
    if (lastScene) $('overlay').classList.remove('hidden');
  } else if (st === 'victory') {
    showScreen(null);
    $('overlay').classList.remove('hidden');
  }
  if (st !== 'wipe' && st !== 'victory') $('overlay').classList.add('hidden');
  $('chat').classList.toggle('hidden', !(st === 'lobby' || st === 'shop') && document.activeElement !== $('chat'));
}

function showScreen(name) {
  for (const s of ['title', 'lobby', 'shop']) $(s).classList.toggle('hidden', s !== name);
}
function showOverlay(html) { $('overlayBody').innerHTML = html; $('overlay').classList.remove('hidden'); }

function renderShop() {
  const p = room.players.find(q => q.id === myId);
  if (!p) return;
  const ph = cfg.PHASES[room.phase];
  $('shopTitle').textContent = room.phase === 0 && room.wipes === 0 ? '出撃準備' : '強化ショップ';
  $('gold').textContent = p.gold;
  $('shopTimer').textContent = room.timer;
  $('shopNext').innerHTML = `次の戦い: <b style="color:${ph.color}">${ph.name}</b>　難易度: ${cfg.DIFFICULTY[room.difficulty].name}` +
    (room.wipes ? `　<span style="color:#ff6b81">全滅 ${room.wipes} 回</span>` : '');

  $('weapons').innerHTML = Object.entries(cfg.WEAPONS).map(([k, w]) => {
    const owned = p.owned.includes(k), eq = p.weapon === k;
    const dps = Math.round(w.dmg * w.rate * w.pellets);
    const label = eq ? '装備中' : owned ? '装備する' : `購入 ${w.cost} G`;
    const dis = eq || (!owned && p.gold < w.cost);
    return `<div class="card ${eq ? 'equipped' : ''}"><div class="t"><span>${w.name}</span><span class="s">基本DPS ${dps}</span></div>
      <div class="d">${w.desc}</div>
      <div class="s">威力 ${w.dmg}×${w.pellets} / 毎秒 ${w.rate}発${w.pierce ? ' / 貫通' : ''}</div>
      <button data-kind="weapon" data-key="${k}" ${dis ? 'disabled' : ''}>${label}</button></div>`;
  }).join('');

  $('upgrades').innerHTML = Object.entries(cfg.UPGRADES).map(([k, u]) => {
    const lv = p.lv[k], max = lv >= u.max;
    const cost = Math.round(u.base * Math.pow(u.growth, lv) / 10) * 10;
    const pips = '●'.repeat(lv) + '○'.repeat(u.max - lv);
    return `<div class="card"><div class="t"><span>${u.name}</span><span class="s">Lv ${lv}/${u.max}</span></div>
      <div class="d">${u.desc}</div><div class="pips">${pips}</div>
      <button data-kind="up" data-key="${k}" ${max || p.gold < cost ? 'disabled' : ''}>${max ? 'MAX' : `強化 ${cost} G`}</button></div>`;
  }).join('');

  $('shopPlayers').innerHTML = room.players.map(q =>
    `<li style="border-color:${q.color}">${esc(q.name)} ${q.ready ? '✅' : '…'} <span class="s">${cfg.WEAPONS[q.weapon].name}</span></li>`).join('');
  $('btnReady').textContent = p.ready ? '準備完了を取り消す' : '準備完了';
}
document.addEventListener('click', e => {
  const b = e.target.closest('button[data-kind]');
  if (b) send({ t: 'buy', kind: b.dataset.kind, key: b.dataset.key });
});

// ---------- スナップショット ----------
function serverNow() { return performance.now() / 1000 + (serverOffset || 0); }

function onSnap(s) {
  const off = s.time - performance.now() / 1000;
  if (serverOffset == null || Math.abs(off - serverOffset) > 0.5) serverOffset = off;
  else serverOffset += (off - serverOffset) * 0.05;

  if (s.ps) for (const p of s.ps) {
    projs.set(p[0], { x: p[1], y: p[2], vx: p[3], vy: p[4], r: p[5], kind: p[6], life: p[7], t0: p[8], enemy: p[9], color: p[10] });
  }
  if (s.rm) for (const id of s.rm) projs.delete(id);
  if (s.ev) for (const ev of s.ev) onEvent(ev);
  snap = s;
  if (s.st === 'fight' && room && room.state !== 'fight') { room.state = 'fight'; onRoom(); }
  if (s.st !== 'fight') projs.clear();
}

function onEvent(ev) {
  switch (ev.e) {
    case 'dmg': floats.push({ k: 'num', x: ev.x + (Math.random() - .5) * 20, y: ev.y, v: ev.v, c: ev.c, t: 0, life: 0.7 }); break;
    case 'boom': floats.push({ k: 'boom', x: ev.x, y: ev.y, r: ev.r, t: 0, life: 0.35 }); break;
    case 'shake': shakeAmt = Math.max(shakeAmt, ev.v); break;
    case 'hurt': if (ev.id === myId) { hurtFlash = 0.35; shakeAmt = Math.max(shakeAmt, 5); } break;
    case 'down': log(`💀 ${ev.name} がダウン！近くに立って蘇生しよう`, '#ff6b81'); break;
    case 'revive': log(`✚ ${ev.by} が ${ev.name} を蘇生した`, '#80ed99'); break;
    case 'msg': log(ev.text, '#ffd166'); break;
    case 'chat': log(`<b style="color:${ev.color}">${esc(ev.name)}</b>: ${esc(ev.text)}`); break;
  }
}

function log(html, color) {
  const d = document.createElement('div');
  d.innerHTML = html;
  if (color) d.style.color = color;
  $('log').appendChild(d);
  setTimeout(() => { d.style.opacity = 0; }, 6000);
  setTimeout(() => d.remove(), 7000);
  while ($('log').children.length > 8) $('log').firstChild.remove();
}

let bannerT = 0, bannerText = '', bannerColor = '#fff';
function banner(text, color) { bannerText = text; bannerColor = color; bannerT = 2.5; }

// ---------- 入力 ----------
const chat = $('chat');
window.addEventListener('keydown', e => {
  if (document.activeElement === chat) {
    if (e.key === 'Enter') {
      if (chat.value.trim()) send({ t: 'chat', text: chat.value });
      chat.value = '';
      chat.blur();
      if (room && room.state === 'fight') chat.classList.add('hidden');
    } else if (e.key === 'Escape') { chat.blur(); }
    return;
  }
  if (document.activeElement && document.activeElement.tagName === 'INPUT') return;
  if (e.key === 'Enter' && room) { chat.classList.remove('hidden'); chat.focus(); e.preventDefault(); return; }
  keys.add(e.code);
  if (e.code === 'Space' || e.code === 'ShiftLeft' || e.code === 'ShiftRight') { tryDash(); e.preventDefault(); }
  if (e.code === 'KeyF') autoFire = !autoFire;
});
window.addEventListener('keyup', e => keys.delete(e.code));
window.addEventListener('blur', () => { keys.clear(); mouse.down = false; });
canvas.addEventListener('mousemove', e => { mouse.x = e.clientX; mouse.y = e.clientY; });
canvas.addEventListener('mousedown', e => {
  if (e.button === 0) mouse.down = true;
  if (e.button === 2) tryDash();
});
window.addEventListener('mouseup', e => { if (e.button === 0) mouse.down = false; });
canvas.addEventListener('contextmenu', e => e.preventDefault());

function myState() {
  if (!snap || !snap.pl) return null;
  return snap.pl.find(p => p[0] === myId);
}
function moveInput() {
  let x = 0, y = 0;
  if (keys.has('KeyW') || keys.has('ArrowUp')) y -= 1;
  if (keys.has('KeyS') || keys.has('ArrowDown')) y += 1;
  if (keys.has('KeyA') || keys.has('ArrowLeft')) x -= 1;
  if (keys.has('KeyD') || keys.has('ArrowRight')) x += 1;
  const l = Math.hypot(x, y);
  return l ? { x: x / l, y: y / l } : { x: 0, y: 0 };
}
function tryDash() {
  const st = myState();
  if (!st || st[6] || me.dashCd > 0 || !room || room.state !== 'fight') return;
  const my = room.players.find(p => p.id === myId);
  let d = moveInput();
  if (!d.x && !d.y) d = { x: Math.cos(me.a), y: Math.sin(me.a) };
  me.dashT = cfg.PLAYER.dashTime;
  me.dashCd = cfg.PLAYER.dashCd * (1 - 0.12 * (my ? my.lv.dash : 0));
  me.dvx = d.x * cfg.PLAYER.dashSpeed;
  me.dvy = d.y * cfg.PLAYER.dashSpeed;
  me.pendingDash = true;
}

// ---------- 画面座標 ----------
let view = { s: 1, ox: 0, oy: 0 };
function resize() {
  const dpr = window.devicePixelRatio || 1;
  canvas.width = innerWidth * dpr;
  canvas.height = innerHeight * dpr;
}
window.addEventListener('resize', resize);
resize();
function computeView() {
  const dpr = window.devicePixelRatio || 1;
  const W = cfg ? cfg.ARENA.w : 1600, H = cfg ? cfg.ARENA.h : 900;
  const s = Math.min(canvas.width / (W + 40), canvas.height / (H + 110));
  view = { s, ox: (canvas.width - W * s) / 2, oy: (canvas.height - H * s) / 2 + 30 * s, dpr };
}
function screenToWorld(x, y) {
  return { x: (x * view.dpr - view.ox) / view.s, y: (y * view.dpr - view.oy) / view.s };
}

// ---------- 更新ループ ----------
let lastT = performance.now();
let sendAcc = 0;
function frame(now) {
  const dt = Math.min(0.05, (now - lastT) / 1000);
  lastT = now;
  computeView();
  update(dt);
  draw(dt);
  requestAnimationFrame(frame);
}

function update(dt) {
  if (!cfg) return;
  const fighting = room && room.state === 'fight' && snap && snap.st === 'fight';
  const st = myState();
  const down = st && st[6];
  const w = screenToWorld(mouse.x, mouse.y);
  me.a = Math.atan2(w.y - me.y, w.x - me.x);
  me.dashCd = Math.max(0, me.dashCd - dt);

  if (fighting && !down) {
    if (me.dashT > 0) {
      me.dashT -= dt;
      me.x += me.dvx * dt; me.y += me.dvy * dt;
    } else {
      const d = moveInput();
      me.x += d.x * cfg.PLAYER.speed * dt;
      me.y += d.y * cfg.PLAYER.speed * dt;
    }
    const r = cfg.PLAYER.r;
    me.x = Math.max(r, Math.min(cfg.ARENA.w - r, me.x));
    me.y = Math.max(r, Math.min(cfg.ARENA.h - r, me.y));
  } else if (st && down) {
    me.x = st[1]; me.y = st[2]; me.dashT = 0;
  }

  sendAcc += dt;
  if (fighting && sendAcc >= 1 / 30) {
    sendAcc = 0;
    send({ t: 'in', x: +me.x.toFixed(1), y: +me.y.toFixed(1), a: +me.a.toFixed(3), f: (mouse.down || autoFire) ? 1 : 0, d: me.pendingDash ? 1 : 0 });
    me.pendingDash = false;
  }

  // 補間
  if (snap && snap.pl) {
    const k = 1 - Math.exp(-dt * 18);
    for (const p of snap.pl) {
      let d = display.get(p[0]);
      if (!d) { d = { x: p[1], y: p[2] }; display.set(p[0], d); }
      d.x += (p[1] - d.x) * k; d.y += (p[2] - d.y) * k;
    }
  }
  if (snap && snap.boss) {
    if (!bossDisp) bossDisp = { x: snap.boss.x, y: snap.boss.y };
    const k = 1 - Math.exp(-dt * (snap.boss.ch ? 30 : 14));
    bossDisp.x += (snap.boss.x - bossDisp.x) * k;
    bossDisp.y += (snap.boss.y - bossDisp.y) * k;
  }

  for (const f of floats) f.t += dt;
  for (let i = floats.length - 1; i >= 0; i--) if (floats[i].t > floats[i].life) floats.splice(i, 1);
  shakeAmt = Math.max(0, shakeAmt - dt * 30);
  hurtFlash = Math.max(0, hurtFlash - dt);
  bannerT = Math.max(0, bannerT - dt);
}

// ---------- 描画 ----------
const PROJ_COLORS = { orb: '#ff4d6d', needle: '#ffb703', drone: '#c77dff', crit: '#ffffff' };

function draw(dt) {
  const W = canvas.width, H = canvas.height;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#05050b';
  ctx.fillRect(0, 0, W, H);
  if (!cfg) { drawBackdrop(); return; }
  if (!snap || snap.st !== 'fight' || !snap.boss) { drawBackdrop(); return; }

  const sx = (Math.random() - .5) * shakeAmt * view.s, sy = (Math.random() - .5) * shakeAmt * view.s;
  ctx.setTransform(view.s, 0, 0, view.s, view.ox + sx, view.oy + sy);
  const AW = cfg.ARENA.w, AH = cfg.ARENA.h;

  // アリーナ
  const ph = cfg.PHASES[snap.phase];
  const grd = ctx.createRadialGradient(AW / 2, AH / 2, 100, AW / 2, AH / 2, 950);
  grd.addColorStop(0, '#15122a'); grd.addColorStop(1, '#09080f');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, AW, AH);
  ctx.strokeStyle = 'rgba(255,255,255,0.035)';
  ctx.lineWidth = 1;
  for (let x = 0; x <= AW; x += 80) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, AH); ctx.stroke(); }
  for (let y = 0; y <= AH; y += 80) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(AW, y); ctx.stroke(); }
  ctx.strokeStyle = ph.color; ctx.lineWidth = 3; ctx.globalAlpha = 0.6;
  ctx.strokeRect(0, 0, AW, AH);
  ctx.globalAlpha = 1;

  const sNow = serverNow();
  drawHazards(sNow, false);
  drawBoss();
  drawMinions();
  drawPlayers();
  drawProjectiles(sNow);
  drawHazards(sNow, true);
  drawFloats();

  // HUD（画面座標）
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (hurtFlash > 0) {
    ctx.fillStyle = `rgba(255,0,40,${hurtFlash * 0.5})`;
    ctx.fillRect(0, 0, W, H);
  }
  drawHUD();
}

function drawBackdrop() {
  const W = canvas.width, H = canvas.height;
  const t = performance.now() / 1000;
  ctx.save();
  ctx.translate(W / 2, H / 2);
  for (let i = 0; i < 6; i++) {
    ctx.strokeStyle = `hsla(${280 + i * 15},80%,60%,${0.08 + i * 0.02})`;
    ctx.lineWidth = 2;
    ctx.beginPath();
    const r = Math.min(W, H) * (0.15 + i * 0.07);
    for (let k = 0; k <= 7; k++) {
      const a = t * (0.1 + i * 0.03) * (i % 2 ? 1 : -1) + k / 7 * TAU;
      k ? ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r) : ctx.moveTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    ctx.stroke();
  }
  ctx.restore();
}

function drawHazards(sNow, top) {
  const t = performance.now() / 1000;
  for (const h of snap.hz || []) {
    const isTop = h.k === 'stack' || h.k === 'spread' || h.nk;
    if (isTop !== top) continue;
    ctx.save();
    switch (h.k) {
      case 'circle': {
        if (h.nk) {
          ctx.fillStyle = `rgba(255,0,30,${0.08 + h.p * 0.3 + Math.sin(t * 20) * 0.04})`;
          ctx.fillRect(0, 0, cfg.ARENA.w, cfg.ARENA.h);
          ctx.fillStyle = '#fff';
          ctx.font = 'bold 64px sans-serif'; ctx.textAlign = 'center';
          ctx.fillText('全 滅 攻 撃', cfg.ARENA.w / 2, cfg.ARENA.h / 2);
          break;
        }
        ctx.fillStyle = 'rgba(255,40,70,0.12)';
        ctx.strokeStyle = 'rgba(255,60,90,0.8)';
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(h.x, h.y, h.r, 0, TAU); ctx.fill(); ctx.stroke();
        ctx.fillStyle = 'rgba(255,40,70,0.35)';
        ctx.beginPath(); ctx.arc(h.x, h.y, h.r * h.p, 0, TAU); ctx.fill();
        break;
      }
      case 'line': {
        ctx.translate(h.x, h.y); ctx.rotate(h.a);
        ctx.fillStyle = `rgba(255,50,80,${0.12 + h.p * 0.2})`;
        ctx.fillRect(0, -h.w / 2, h.len, h.w);
        ctx.strokeStyle = 'rgba(255,80,100,0.7)'; ctx.setLineDash([16, 10]);
        ctx.strokeRect(0, -h.w / 2, h.len, h.w);
        break;
      }
      case 'beam': {
        ctx.translate(h.x, h.y); ctx.rotate(h.a);
        if (!h.on) {
          ctx.strokeStyle = `rgba(0,229,255,${0.3 + h.p * 0.5})`;
          ctx.lineWidth = 2 + h.p * 4; ctx.setLineDash([20, 12]);
          ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(h.len, 0); ctx.stroke();
        } else {
          const g = ctx.createLinearGradient(0, -h.w / 2, 0, h.w / 2);
          g.addColorStop(0, 'rgba(0,229,255,0)'); g.addColorStop(0.5, 'rgba(220,255,255,1)'); g.addColorStop(1, 'rgba(0,229,255,0)');
          ctx.fillStyle = g;
          ctx.fillRect(0, -h.w / 2 - 6, h.len, h.w + 12);
          ctx.fillStyle = '#fff';
          ctx.fillRect(0, -h.w / 6, h.len, h.w / 3);
        }
        break;
      }
      case 'wave': {
        if (!h.on) {
          ctx.strokeStyle = `rgba(0,229,255,${0.3 + 0.5 * Math.abs(Math.sin(t * 15))})`;
          ctx.lineWidth = 6;
          ctx.beginPath(); ctx.arc(h.x, h.y, h.r + 20 + (1 - h.p) * 50, 0, TAU); ctx.stroke();
        } else {
          ctx.strokeStyle = 'rgba(0,229,255,0.85)';
          ctx.lineWidth = h.th;
          ctx.shadowColor = '#00e5ff'; ctx.shadowBlur = 20;
          ctx.beginPath(); ctx.arc(h.x, h.y, h.R, 0, TAU); ctx.stroke();
        }
        break;
      }
      case 'spread':
      case 'stack': {
        const col = h.k === 'stack' ? '255,209,102' : '199,125,255';
        const px = h.f === myId ? me.x : h.x, py = h.f === myId ? me.y : h.y;
        ctx.fillStyle = `rgba(${col},0.13)`;
        ctx.strokeStyle = `rgba(${col},0.9)`;
        ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(px, py, h.r, 0, TAU); ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.arc(px, py, h.r, -Math.PI / 2, -Math.PI / 2 + TAU * (1 - h.p)); ctx.lineWidth = 7; ctx.stroke();
        ctx.fillStyle = `rgb(${col})`;
        ctx.font = 'bold 22px sans-serif'; ctx.textAlign = 'center';
        ctx.fillText(h.k === 'stack' ? '▼ 集合 ▼' : '◆ 散開 ◆', px, py - h.r - 10);
        if (h.k === 'stack') {
          for (let i = 0; i < 4; i++) {
            const a = i * Math.PI / 2 + t;
            const rr = h.r * (0.55 + 0.3 * ((t * 1.5) % 1));
            ctx.save(); ctx.translate(px + Math.cos(a) * rr, py + Math.sin(a) * rr); ctx.rotate(a + Math.PI);
            ctx.beginPath(); ctx.moveTo(10, 0); ctx.lineTo(-6, -8); ctx.lineTo(-6, 8); ctx.closePath(); ctx.fill();
            ctx.restore();
          }
        }
        break;
      }
    }
    ctx.restore();
  }
}

function drawBoss() {
  const b = snap.boss;
  const x = bossDisp.x, y = bossDisp.y, R = cfg.BOSS.r;
  const ph = cfg.PHASES[snap.phase];
  const t = performance.now() / 1000;
  ctx.save();
  ctx.translate(x, y);
  ctx.shadowColor = b.en ? '#ff0000' : ph.color;
  ctx.shadowBlur = 40;
  // 外殻
  ctx.rotate(b.sp);
  ctx.fillStyle = '#1a0f2e';
  ctx.strokeStyle = b.en ? '#ff2a2a' : ph.color;
  ctx.lineWidth = 4;
  const spikes = 6 + snap.phase * 2;
  ctx.beginPath();
  for (let i = 0; i <= spikes * 2; i++) {
    const a = i / (spikes * 2) * TAU;
    const rr = i % 2 ? R * 0.78 : R * 1.12;
    i ? ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : ctx.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
  }
  ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.rotate(-b.sp * 2);
  ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 2;
  ctx.beginPath();
  for (let i = 0; i <= 3; i++) { const a = i / 3 * TAU; i ? ctx.lineTo(Math.cos(a) * R * .6, Math.sin(a) * R * .6) : ctx.moveTo(Math.cos(a) * R * .6, Math.sin(a) * R * .6); }
  ctx.stroke();
  ctx.restore();
  // 目
  ctx.save();
  ctx.translate(x, y);
  const target = { x: me.x - x, y: me.y - y };
  const ta = Math.atan2(target.y, target.x);
  ctx.fillStyle = '#fff';
  ctx.beginPath(); ctx.ellipse(0, 0, R * 0.38, R * 0.24, 0, 0, TAU); ctx.fill();
  ctx.fillStyle = b.en ? '#ff0000' : ph.color;
  ctx.beginPath(); ctx.arc(Math.cos(ta) * R * 0.14, Math.sin(ta) * R * 0.08, R * 0.15 + Math.sin(t * 6) * 2, 0, TAU); ctx.fill();
  ctx.fillStyle = '#000';
  ctx.beginPath(); ctx.arc(Math.cos(ta) * R * 0.16, Math.sin(ta) * R * 0.09, R * 0.06, 0, TAU); ctx.fill();
  if (b.sh) {
    ctx.strokeStyle = `rgba(180,120,255,${0.5 + 0.3 * Math.sin(t * 8)})`;
    ctx.lineWidth = 6;
    ctx.beginPath(); ctx.arc(0, 0, R * 1.35, 0, TAU); ctx.stroke();
    ctx.fillStyle = 'rgba(180,120,255,0.1)'; ctx.fill();
  }
  ctx.restore();
}

function drawMinions() {
  const t = performance.now() / 1000;
  for (const m of snap.mi || []) {
    let d = display.get(m[0]);
    if (!d) { d = { x: m[1], y: m[2] }; display.set(m[0], d); }
    d.x += (m[1] - d.x) * 0.3; d.y += (m[2] - d.y) * 0.3;
    ctx.save();
    ctx.translate(d.x, d.y);
    ctx.rotate(t * 3);
    ctx.shadowColor = '#c77dff'; ctx.shadowBlur = 15;
    ctx.fillStyle = '#2b1048'; ctx.strokeStyle = '#c77dff'; ctx.lineWidth = 3;
    ctx.beginPath();
    for (let i = 0; i < 4; i++) { const a = i / 4 * TAU; ctx.lineTo(Math.cos(a) * 24, Math.sin(a) * 24); }
    ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
    bar(d.x - 22, d.y - 36, 44, 5, m[3] / m[4], '#c77dff');
  }
}

function drawPlayers() {
  const t = performance.now() / 1000;
  for (const p of snap.pl) {
    const [id, , , a, hp, mhp, down, rev, inv, weapon, firing] = p;
    const info = room && room.players.find(q => q.id === id);
    const color = info ? info.color : '#fff';
    const isMe = id === myId;
    const pos = isMe ? me : display.get(id) || { x: p[1], y: p[2] };
    const ang = isMe ? me.a : a;
    const R = cfg.PLAYER.r;
    ctx.save();
    ctx.translate(pos.x, pos.y);
    if (down) {
      ctx.globalAlpha = 0.6;
      ctx.strokeStyle = color; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(-10, -10); ctx.lineTo(10, 10); ctx.moveTo(10, -10); ctx.lineTo(-10, 10); ctx.stroke();
      ctx.globalAlpha = 1;
      ctx.strokeStyle = 'rgba(128,237,153,0.35)'; ctx.setLineDash([6, 6]);
      ctx.beginPath(); ctx.arc(0, 0, cfg.PLAYER.reviveRadius, 0, TAU); ctx.stroke();
      ctx.setLineDash([]);
      ctx.strokeStyle = '#80ed99'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(0, 0, 24, -Math.PI / 2, -Math.PI / 2 + TAU * rev); ctx.stroke();
      ctx.fillStyle = '#ff6b81'; ctx.font = 'bold 13px sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('ダウン', 0, -30);
    } else {
      const blink = (isMe ? me.dashT > 0 : false) || (inv && Math.floor(t * 20) % 2);
      ctx.globalAlpha = blink ? 0.45 : 1;
      ctx.shadowColor = color; ctx.shadowBlur = isMe ? 18 : 10;
      ctx.fillStyle = color;
      ctx.beginPath(); ctx.arc(0, 0, R, 0, TAU); ctx.fill();
      ctx.shadowBlur = 0;
      ctx.rotate(ang);
      ctx.fillStyle = '#eee';
      const gl = weapon === 'railgun' ? 26 : weapon === 'shotgun' ? 18 : 20;
      const gw = weapon === 'shotgun' || weapon === 'minigun' ? 8 : 6;
      ctx.fillRect(R - 4, -gw / 2, gl, gw);
      ctx.globalAlpha = 1;
      if (isMe) { ctx.rotate(-ang); ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(0, 0, R + 4, 0, TAU); ctx.stroke(); }
    }
    ctx.restore();
    if (!down) bar(pos.x - 20, pos.y + R + 6, 40, 4, hp / mhp, hp / mhp > 0.35 ? '#80ed99' : '#ff4d6d');
    if (info) {
      ctx.fillStyle = 'rgba(255,255,255,0.8)'; ctx.font = '12px sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(info.name, pos.x, pos.y - R - 8 - (down ? 22 : 0));
    }
  }
}

function drawProjectiles(sNow) {
  for (const [id, p] of projs) {
    const age = sNow - p.t0;
    if (age > p.life + 0.1) { projs.delete(id); continue; }
    if (age < -0.05) continue;
    const x = p.x + p.vx * age, y = p.y + p.vy * age;
    if (p.enemy) {
      const c = PROJ_COLORS[p.kind] || '#ff4d6d';
      ctx.fillStyle = c;
      ctx.shadowColor = c; ctx.shadowBlur = 12;
      ctx.beginPath(); ctx.arc(x, y, p.r, 0, TAU); ctx.fill();
      ctx.shadowBlur = 0;
      ctx.fillStyle = '#fff';
      ctx.beginPath(); ctx.arc(x, y, p.r * 0.45, 0, TAU); ctx.fill();
    } else {
      const a = Math.atan2(p.vy, p.vx);
      const len = p.kind === 'railgun' ? 46 : 14;
      ctx.strokeStyle = p.kind === 'crit' ? '#fff' : p.color || '#fff';
      ctx.globalAlpha = 0.85;
      ctx.lineWidth = p.r * (p.kind === 'crit' ? 1.4 : 1);
      ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - Math.cos(a) * len, y - Math.sin(a) * len); ctx.stroke();
      ctx.globalAlpha = 1;
    }
  }
}

function drawFloats() {
  for (const f of floats) {
    const k = f.t / f.life;
    if (f.k === 'num') {
      ctx.globalAlpha = 1 - k;
      ctx.fillStyle = f.c ? '#ffd166' : '#fff';
      ctx.font = `bold ${f.c ? 22 : 15}px sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText(f.v + (f.c ? '!' : ''), f.x, f.y - 20 - k * 30);
    } else if (f.k === 'boom') {
      ctx.globalAlpha = 1 - k;
      ctx.fillStyle = 'rgba(255,120,80,0.5)';
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r * (0.8 + k * 0.3), 0, TAU); ctx.fill();
    }
  }
  ctx.globalAlpha = 1;
}

function bar(x, y, w, h, ratio, color) {
  ctx.fillStyle = 'rgba(0,0,0,0.6)';
  ctx.fillRect(x - 1, y - 1, w + 2, h + 2);
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w * Math.max(0, Math.min(1, ratio)), h);
}

function drawHUD() {
  const W = canvas.width, H = canvas.height;
  const u = view.s * 1.0;
  const b = snap.boss;
  const ph = cfg.PHASES[snap.phase];
  // ボスHP
  const bw = Math.min(W * 0.6, 900 * u), bx = (W - bw) / 2, by = 14 * u;
  ctx.fillStyle = '#fff';
  ctx.font = `bold ${18 * u}px sans-serif`;
  ctx.textAlign = 'center';
  ctx.fillText(`${cfg.BOSS.name} — ${ph.name}`, W / 2, by + 16 * u);
  ctx.fillStyle = 'rgba(0,0,0,0.7)';
  ctx.fillRect(bx - 2, by + 24 * u - 2, bw + 4, 18 * u + 4);
  const g = ctx.createLinearGradient(bx, 0, bx + bw, 0);
  g.addColorStop(0, ph.color); g.addColorStop(1, '#fff');
  ctx.fillStyle = b.sh ? '#8a5cff' : g;
  ctx.fillRect(bx, by + 24 * u, bw * (b.hp / b.mhp), 18 * u);
  ctx.fillStyle = '#fff';
  ctx.font = `${12 * u}px sans-serif`;
  ctx.fillText(`${b.hp.toLocaleString()} / ${b.mhp.toLocaleString()}${b.sh ? '  [シールド: 眷属を倒せ]' : ''}`, W / 2, by + 37 * u);
  // フェーズ表示
  for (let i = 0; i < cfg.PHASES.length; i++) {
    ctx.fillStyle = i < snap.phase ? '#555' : i === snap.phase ? cfg.PHASES[i].color : 'rgba(255,255,255,0.2)';
    ctx.beginPath(); ctx.arc(bx + bw + 20 * u + i * 16 * u, by + 33 * u, 5 * u, 0, TAU); ctx.fill();
  }
  // 制限時間
  ctx.textAlign = 'left';
  ctx.font = `bold ${16 * u}px sans-serif`;
  ctx.fillStyle = snap.enr < 20 ? '#ff4d6d' : '#ccc';
  ctx.fillText(b.en ? '⚠ ENRAGE' : `⏱ ${fmtTime(snap.enr)}`, bx - 110 * u, by + 37 * u);

  // 自分のステータス
  const st = myState();
  const my = room && room.players.find(p => p.id === myId);
  if (st && my) {
    const x = view.ox + 10 * u, y = H - 18 * u;
    ctx.textAlign = 'left';
    ctx.font = `bold ${15 * u}px sans-serif`;
    ctx.fillStyle = '#fff';
    ctx.fillText(`HP ${st[4]} / ${st[5]}`, x, y - 26 * u);
    bar(x + 140 * u, y - 38 * u, 220 * u, 14 * u, st[4] / st[5], st[4] / st[5] > 0.35 ? '#80ed99' : '#ff4d6d');
    ctx.fillStyle = '#ccc';
    ctx.font = `${13 * u}px sans-serif`;
    const dashReady = me.dashCd <= 0;
    ctx.fillText(`${cfg.WEAPONS[my.weapon].name}　ダッシュ ${dashReady ? 'OK' : me.dashCd.toFixed(1) + 's'}　💰${my.gold}G${autoFire ? '　[連射ON]' : ''}`, x, y);
    if (st[6]) {
      ctx.textAlign = 'center';
      ctx.font = `bold ${26 * u}px sans-serif`;
      ctx.fillStyle = '#ff6b81';
      ctx.fillText('ダウン中 — 仲間の蘇生を待て', W / 2, H / 2 + 120 * u);
    }
  }
  // パーティ
  let py = 70 * u;
  ctx.textAlign = 'right';
  for (const p of snap.pl) {
    const info = room && room.players.find(q => q.id === p[0]);
    if (!info) continue;
    const x = W - view.ox - 10 * u;
    ctx.fillStyle = info.color;
    ctx.font = `${13 * u}px sans-serif`;
    ctx.fillText(`${info.name}${p[6] ? ' 💀' : ''}`, x, py);
    bar(x - 120 * u, py + 5 * u, 120 * u, 6 * u, p[4] / p[5], p[6] ? '#555' : '#80ed99');
    py += 32 * u;
  }
  // バナー
  if (bannerT > 0) {
    ctx.globalAlpha = Math.min(1, bannerT);
    ctx.textAlign = 'center';
    ctx.font = `bold ${54 * u}px sans-serif`;
    ctx.fillStyle = bannerColor;
    ctx.shadowColor = bannerColor; ctx.shadowBlur = 30;
    ctx.fillText(bannerText, W / 2, H * 0.4);
    ctx.shadowBlur = 0;
    ctx.globalAlpha = 1;
  }
}

function fmtTime(s) {
  s = Math.max(0, s);
  const m = Math.floor(s / 60), r = Math.floor(s % 60);
  return `${m}:${String(r).padStart(2, '0')}`;
}
function esc(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }

requestAnimationFrame(frame);
})();
