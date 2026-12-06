// ルーム: ロビー → ショップ → フェーズ戦闘 → ショップ … → 勝利
const C = require('./config');
const { Boss } = require('./boss');

const COLORS = ['#4cc9f0', '#f72585', '#80ed99', '#ffd166'];
const TAU = Math.PI * 2;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

function distSeg(px, py, x1, y1, x2, y2) {
  const dx = x2 - x1, dy = y2 - y1;
  const l2 = dx * dx + dy * dy || 1;
  const t = clamp(((px - x1) * dx + (py - y1) * dy) / l2, 0, 1);
  return Math.hypot(px - (x1 + dx * t), py - (y1 + dy * t));
}

class Room {
  constructor(code, onEmpty) {
    this.code = code;
    this.onEmpty = onEmpty;
    this.players = new Map(); // id -> player
    this.hostId = null;
    this.difficulty = 'hard';
    this.state = 'lobby'; // lobby | shop | fight | wipe | victory
    this.phase = 0;
    this.time = 0;
    this.stateTimer = 0;
    this.nextId = 1;
    this.projs = [];
    this.hazards = [];
    this.minions = [];
    this.boss = null;
    this.spawned = [];
    this.removed = [];
    this.events = [];
    this.wipes = 0;
    this.runTime = 0;
    this.phaseTime = 0;
    this.loop = setInterval(() => this.tick(1 / C.TICK_RATE), 1000 / C.TICK_RATE);
  }

  get diffCfg() { return C.DIFFICULTY[this.difficulty]; }

  // ---------- 接続 ----------
  addPlayer(ws, name) {
    if (this.players.size >= C.MAX_PLAYERS) return 'ルームが満員です';
    if (this.state !== 'lobby') return 'このルームは既に出撃中です';
    const used = new Set([...this.players.values()].map(p => p.color));
    const id = 'p' + (this.nextId++);
    const p = {
      id, ws, name: String(name || 'Player').slice(0, 12),
      color: COLORS.find(c => !used.has(c)) || '#fff',
      x: 300, y: 700, a: 0, firing: false,
      hp: C.PLAYER.hp, down: false, rev: 0, inv: 0, fireCd: 0,
      gold: C.START_GOLD, weapon: 'blaster', owned: ['blaster'],
      lv: Object.fromEntries(Object.keys(C.UPGRADES).map(k => [k, 0])),
      ready: false, stats: { dmg: 0, downs: 0, revives: 0 }, phaseDmg: 0, phaseDowned: false,
    };
    this.players.set(id, p);
    if (!this.hostId) this.hostId = id;
    ws.playerId = id;
    ws.room = this;
    this.send(p, {
      t: 'welcome', id, code: this.code,
      cfg: {
        ARENA: C.ARENA, PLAYER: C.PLAYER, WEAPONS: C.WEAPONS, UPGRADES: C.UPGRADES,
        PHASES: C.PHASES, DIFFICULTY: C.DIFFICULTY, BOSS: C.BOSS, TICK_RATE: C.TICK_RATE,
      },
    });
    this.broadcastRoom();
    return null;
  }

  removePlayer(id) {
    const p = this.players.get(id);
    if (!p) return;
    this.players.delete(id);
    if (this.hostId === id) this.hostId = this.players.keys().next().value || null;
    if (this.players.size === 0) {
      clearInterval(this.loop);
      this.onEmpty(this.code);
      return;
    }
    this.event({ e: 'msg', text: `${p.name} が退出しました` });
    this.broadcastRoom();
  }

  send(p, msg) {
    if (p.ws.readyState === 1) p.ws.send(JSON.stringify(msg));
  }

  broadcast(msg) {
    const s = JSON.stringify(msg);
    for (const p of this.players.values()) if (p.ws.readyState === 1) p.ws.send(s);
  }

  event(ev) { this.events.push(ev); }

  maxHp(p) { return C.PLAYER.hp + p.lv.hp * 25; }

  roomInfo() {
    return {
      t: 'room', code: this.code, host: this.hostId, state: this.state, difficulty: this.difficulty,
      phase: this.phase, timer: Math.ceil(this.stateTimer), wipes: this.wipes, runTime: this.runTime,
      players: [...this.players.values()].map(p => ({
        id: p.id, name: p.name, color: p.color, gold: p.gold, weapon: p.weapon, owned: p.owned,
        lv: p.lv, ready: p.ready, stats: p.stats,
      })),
    };
  }

  broadcastRoom() { this.broadcast(this.roomInfo()); }

  // ---------- メッセージ ----------
  onMessage(id, m) {
    const p = this.players.get(id);
    if (!p) return;
    switch (m.t) {
      case 'in': {
        if (this.state !== 'fight' || p.down) { p.firing = false; return; }
        const r = C.PLAYER.r;
        if (Number.isFinite(m.x) && Number.isFinite(m.y)) {
          p.x = clamp(m.x, r, C.ARENA.w - r);
          p.y = clamp(m.y, r, C.ARENA.h - r);
        }
        if (Number.isFinite(m.a)) p.a = m.a;
        p.firing = !!m.f;
        if (m.d) p.inv = Math.max(p.inv, C.PLAYER.dashTime + 0.05);
        break;
      }
      case 'diff':
        if (id === this.hostId && this.state === 'lobby' && C.DIFFICULTY[m.v]) {
          this.difficulty = m.v;
          this.broadcastRoom();
        }
        break;
      case 'start':
        if (id === this.hostId && this.state === 'lobby') {
          this.phase = Math.min(C.PHASES.length - 1, Number(process.env.RAID_START_PHASE) || 0); // テスト用
          this.enterShop(true);
        }
        break;
      case 'buy': this.buy(p, m); break;
      case 'ready':
        if (this.state === 'shop') {
          p.ready = !p.ready;
          this.broadcastRoom();
          if ([...this.players.values()].every(q => q.ready)) this.startPhase();
        }
        break;
      case 'lobby':
        if (id === this.hostId && (this.state === 'victory')) this.resetToLobby();
        break;
      case 'chat':
        if (typeof m.text === 'string' && m.text.trim()) {
          this.event({ e: 'chat', name: p.name, color: p.color, text: m.text.slice(0, 80) });
        }
        break;
    }
  }

  buy(p, m) {
    if (this.state !== 'shop' && this.state !== 'lobby') return;
    if (m.kind === 'weapon') {
      const w = C.WEAPONS[m.key];
      if (!w) return;
      if (!p.owned.includes(m.key)) {
        if (p.gold < w.cost) return;
        p.gold -= w.cost;
        p.owned.push(m.key);
      }
      p.weapon = m.key;
    } else if (m.kind === 'up') {
      const u = C.UPGRADES[m.key];
      if (!u || p.lv[m.key] >= u.max) return;
      const cost = C.upgradeCost(m.key, p.lv[m.key]);
      if (p.gold < cost) return;
      p.gold -= cost;
      p.lv[m.key]++;
    }
    this.broadcastRoom();
  }

  // ---------- 状態遷移 ----------
  resetToLobby() {
    this.state = 'lobby';
    this.phase = 0;
    this.wipes = 0;
    this.runTime = 0;
    this.clearField();
    this.boss = null;
    for (const p of this.players.values()) {
      Object.assign(p, {
        gold: C.START_GOLD, weapon: 'blaster', owned: ['blaster'], ready: false,
        lv: Object.fromEntries(Object.keys(C.UPGRADES).map(k => [k, 0])),
        stats: { dmg: 0, downs: 0, revives: 0 },
      });
    }
    this.broadcastRoom();
  }

  clearField() {
    for (const pr of this.projs) this.removed.push(pr.id);
    this.projs = [];
    this.hazards = [];
    this.minions = [];
  }

  enterShop(first) {
    this.state = 'shop';
    this.stateTimer = first ? C.SHOP_TIME + 15 : C.SHOP_TIME;
    this.clearField();
    for (const p of this.players.values()) p.ready = false;
    this.broadcastRoom();
  }

  startPhase() {
    this.state = 'fight';
    this.clearField();
    this.phaseTime = 0;
    const ph = C.PHASES[this.phase];
    const maxHp = Math.round(ph.hp * C.hpScale(this.players.size) * this.diffCfg.hp * (Number(process.env.RAID_HP_MULT) || 1));
    this.boss = new Boss(this, this.phase, maxHp);
    const n = this.players.size;
    let i = 0;
    for (const p of this.players.values()) {
      const x = C.ARENA.w / 2 + (i - (n - 1) / 2) * 90;
      Object.assign(p, { x, y: C.ARENA.h - 120, hp: this.maxHp(p), down: false, rev: 0, inv: 1.5, fireCd: 0, ready: false, phaseDmg: 0, phaseDowned: false });
      i++;
    }
    this.broadcastRoom();
    this.broadcast({ t: 'phase', phase: this.phase, name: ph.name, positions: [...this.players.values()].map(p => [p.id, p.x, p.y]) });
  }

  phaseClear() {
    const reward = C.PHASE_REWARD[this.phase];
    const list = [...this.players.values()];
    const mvp = list.reduce((a, b) => (b.phaseDmg > a.phaseDmg ? b : a), list[0]);
    const results = list.map(p => {
      let g = reward, notes = [`フェーズ報酬 +${reward}`];
      if (!p.phaseDowned) { g += C.SURVIVAL_BONUS; notes.push(`生存ボーナス +${C.SURVIVAL_BONUS}`); }
      if (p === mvp && list.length > 1) { g += C.MVP_BONUS; notes.push(`MVPボーナス +${C.MVP_BONUS}`); }
      p.gold += g;
      return { id: p.id, name: p.name, gold: g, notes, dmg: Math.round(p.phaseDmg) };
    });
    this.clearField();
    this.boss.clearTimers();
    if (this.phase >= C.PHASES.length - 1) {
      this.state = 'victory';
      this.broadcastRoom();
      this.broadcast({ t: 'victory', time: this.runTime, wipes: this.wipes });
      return;
    }
    this.broadcast({ t: 'clear', phase: this.phase, results });
    this.phase++;
    this.state = 'wipe'; // 演出用の待ち
    this.stateTimer = 3.5;
    this.afterPause = 'shop';
    this.broadcastRoom();
  }

  wipe() {
    this.wipes++;
    this.clearField();
    this.boss.clearTimers();
    this.broadcast({ t: 'wipe', phase: this.phase });
    this.state = 'wipe';
    this.stateTimer = 3.5;
    this.afterPause = 'shop';
    this.broadcastRoom();
  }

  // ---------- スポーン ----------
  spawnEnemyBullet(x, y, a, speed, r, dmg, kind) {
    const d = this.diffCfg;
    const sp = speed * d.speed;
    const pr = { id: this.nextId++, x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, r, dmg: dmg * d.dmg, kind, enemy: true, life: 6, t0: this.time };
    this.projs.push(pr);
    this.spawned.push(pr);
  }

  spawnPlayerBullet(p, a, w, dmg, crit) {
    const pr = {
      id: this.nextId++, x: p.x + Math.cos(a) * 18, y: p.y + Math.sin(a) * 18,
      vx: Math.cos(a) * w.speed, vy: Math.sin(a) * w.speed, r: w.r, dmg, crit,
      kind: crit ? 'crit' : p.weapon, owner: p.id, color: p.color, enemy: false,
      life: w.life, pierce: w.pierce, hit: new Set(), t0: this.time,
    };
    this.projs.push(pr);
    this.spawned.push(pr);
  }

  addHazard(h) {
    h.id = this.nextId++;
    h.t = 0;
    h.hit = new Set();
    if (!h.nuke) h.dmg *= this.diffCfg.dmg;
    this.hazards.push(h);
  }

  spawnMinion(angle) {
    const hp = Math.round(320 * C.hpScale(this.players.size) * this.diffCfg.hp * (Number(process.env.RAID_HP_MULT) || 1));
    this.minions.push({ id: this.nextId++, ang: angle, x: this.boss.x, y: this.boss.y, hp, mhp: hp, fire: 1 + Math.random() * 1.5, orbit: 190 });
  }

  alivePlayers() { return [...this.players.values()].filter(p => !p.down); }
  playerCount() { return this.players.size; }
  shake(v) { this.event({ e: 'shake', v }); }

  // ---------- ダメージ ----------
  hurt(p, dmg, ignoreInv = false) {
    if (p.down || dmg <= 0) return;
    if (!ignoreInv && p.inv > 0) return;
    p.hp -= dmg;
    p.inv = C.PLAYER.hitInvuln;
    this.event({ e: 'hurt', id: p.id, v: Math.round(dmg) });
    if (p.hp <= 0) {
      p.hp = 0;
      p.down = true;
      p.rev = 0;
      p.firing = false;
      p.stats.downs++;
      p.phaseDowned = true;
      this.event({ e: 'down', id: p.id, name: p.name });
    }
  }

  damageBoss(p, dmg, x, y, crit) {
    const b = this.boss;
    let real = dmg;
    if (this.minions.length > 0 && this.phase >= 2) real *= 0.2; // 眷属がいる間はシールド
    b.hp -= real;
    p.stats.dmg += real;
    p.phaseDmg += real;
    this.event({ e: 'dmg', x: Math.round(x), y: Math.round(y), v: Math.round(real), c: crit ? 1 : 0 });
  }

  // ---------- メインループ ----------
  tick(dt) {
    this.time += dt;
    if (this.state === 'shop') {
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) this.startPhase();
      else if (Math.ceil(this.stateTimer + dt) !== Math.ceil(this.stateTimer)) this.broadcast({ t: 'timer', v: Math.ceil(this.stateTimer) });
    } else if (this.state === 'wipe') {
      this.stateTimer -= dt;
      if (this.stateTimer <= 0) this.enterShop(false);
    } else if (this.state === 'fight') {
      this.updateFight(dt);
    }
    this.sendSnapshot();
  }

  updateFight(dt) {
    this.runTime += dt;
    this.phaseTime += dt;
    const b = this.boss;
    const ph = C.PHASES[this.phase];
    if (this.phaseTime > ph.enrage) b.enrage();
    b.update(dt);

    const players = [...this.players.values()];

    // プレイヤー: 射撃・再生・蘇生
    for (const p of players) {
      if (p.inv > 0) p.inv -= dt;
      if (p.down) continue;
      const mhp = this.maxHp(p);
      if (p.lv.regen > 0) p.hp = Math.min(mhp, p.hp + p.lv.regen * 1.2 * dt);
      p.fireCd -= dt;
      if (p.firing && p.fireCd <= 0) {
        const w = C.WEAPONS[p.weapon];
        p.fireCd = 1 / (w.rate * (1 + 0.12 * p.lv.rate));
        const n = w.pellets + p.lv.multi * w.multiAdd;
        const extraSpread = p.lv.multi * 0.07;
        for (let i = 0; i < n; i++) {
          const off = n > 1 ? (i / (n - 1) - 0.5) * (w.spread * (w.pellets > 1 ? 1 : 0) + extraSpread) : 0;
          const a = p.a + off + (Math.random() - 0.5) * (w.pellets > 1 ? w.spread * 0.4 : w.spread);
          const crit = Math.random() < p.lv.crit * 0.08;
          const dmg = w.dmg * (1 + 0.2 * p.lv.dmg) * (crit ? 2.2 : 1);
          this.spawnPlayerBullet(p, a, w, dmg, crit);
        }
      }
      // ダウン中の仲間を蘇生
      for (const q of players) {
        if (!q.down || q === p) continue;
        if (Math.hypot(q.x - p.x, q.y - p.y) < C.PLAYER.reviveRadius) {
          q.rev += dt / C.PLAYER.reviveTime;
          q.reviving = true;
          if (q.rev >= 1) {
            q.down = false;
            q.hp = this.maxHp(q) * C.PLAYER.reviveHpRatio;
            q.inv = 2;
            q.rev = 0;
            p.stats.revives++;
            this.event({ e: 'revive', id: q.id, by: p.name, name: q.name });
          }
        }
      }
    }
    for (const q of players) {
      if (q.down && !q.reviving) q.rev = Math.max(0, q.rev - dt * 0.25);
      q.reviving = false;
    }

    // 眷属
    for (const m of this.minions) {
      m.ang += dt * 0.7;
      const tx = b.x + Math.cos(m.ang) * m.orbit, ty = b.y + Math.sin(m.ang) * m.orbit;
      m.x += (tx - m.x) * Math.min(1, dt * 3);
      m.y += (ty - m.y) * Math.min(1, dt * 3);
      m.fire -= dt * this.diffCfg.rate;
      if (m.fire <= 0) {
        m.fire = 1.7;
        const alive = this.alivePlayers();
        if (alive.length) {
          const t = alive[Math.floor(Math.random() * alive.length)];
          const a = Math.atan2(t.y - m.y, t.x - m.x);
          for (let i = -1; i <= 1; i++) this.spawnEnemyBullet(m.x, m.y, a + i * 0.18, 280, 7, 14, 'drone');
        }
      }
    }

    // 弾
    const W = C.ARENA.w, H = C.ARENA.h;
    const keep = [];
    for (const pr of this.projs) {
      pr.x += pr.vx * dt;
      pr.y += pr.vy * dt;
      pr.life -= dt;
      let dead = pr.life <= 0 || pr.x < -50 || pr.x > W + 50 || pr.y < -50 || pr.y > H + 50;
      if (!dead && pr.enemy) {
        for (const p of players) {
          if (p.down || p.inv > 0) continue;
          if (Math.hypot(p.x - pr.x, p.y - pr.y) < pr.r + C.PLAYER.r - 3) {
            this.hurt(p, pr.dmg);
            dead = true;
            this.removed.push(pr.id);
            break;
          }
        }
      } else if (!dead) {
        const owner = this.players.get(pr.owner);
        if (owner) {
          for (const m of this.minions) {
            if (m.hp <= 0 || pr.hit.has(m.id)) continue;
            if (Math.hypot(m.x - pr.x, m.y - pr.y) < 22 + pr.r) {
              m.hp -= pr.dmg;
              owner.stats.dmg += pr.dmg;
              owner.phaseDmg += pr.dmg;
              this.event({ e: 'dmg', x: Math.round(pr.x), y: Math.round(pr.y), v: Math.round(pr.dmg), c: pr.crit ? 1 : 0 });
              pr.hit.add(m.id);
              if (pr.hit.size > pr.pierce) { dead = true; break; }
            }
          }
          if (!dead && !pr.hit.has('boss') && Math.hypot(b.x - pr.x, b.y - pr.y) < b.r + pr.r) {
            this.damageBoss(owner, pr.dmg, pr.x, pr.y, pr.crit);
            pr.hit.add('boss');
            if (pr.hit.size > pr.pierce) dead = true;
          }
          if (dead) this.removed.push(pr.id);
        } else dead = true;
      }
      if (!dead) keep.push(pr);
    }
    this.projs = keep;
    const before = this.minions.length;
    this.minions = this.minions.filter(m => m.hp > 0);
    if (before && !this.minions.length) this.event({ e: 'msg', text: '眷属を全滅させた！ シールド解除' });

    // ボス・眷属との接触
    for (const p of players) {
      if (p.down) continue;
      if (Math.hypot(p.x - b.x, p.y - b.y) < b.r + C.PLAYER.r) this.hurt(p, b.contactDmg * this.diffCfg.dmg);
      for (const m of this.minions) if (Math.hypot(p.x - m.x, p.y - m.y) < 22 + C.PLAYER.r) this.hurt(p, 15 * this.diffCfg.dmg);
    }

    this.updateHazards(dt, players);

    if (b.hp <= 0) { b.hp = 0; this.phaseClear(); return; }
    if (players.every(p => p.down)) this.wipe();
  }

  updateHazards(dt, players) {
    const b = this.boss;
    const keep = [];
    for (const h of this.hazards) {
      h.t += dt;
      if (h.follow) {
        const p = this.players.get(h.follow);
        if (p && h.t < h.warn) { h.x = p.x; h.y = p.y; }
      }
      if (h.anchor === 'boss') { h.x = b.x; h.y = b.y; }
      let done = false;
      switch (h.k) {
        case 'circle':
        case 'line':
          if (h.t >= h.warn) {
            if (h.k === 'circle') {
              for (const p of players) if (!p.down && Math.hypot(p.x - h.x, p.y - h.y) < h.r + C.PLAYER.r * 0.5) this.hurt(p, h.dmg, h.nuke);
              this.event({ e: 'boom', x: Math.round(h.x), y: Math.round(h.y), r: h.r });
            }
            done = true;
          }
          break;
        case 'spread':
          if (h.t >= h.warn) {
            for (const p of players) if (!p.down && Math.hypot(p.x - h.x, p.y - h.y) < h.r) this.hurt(p, h.dmg, true);
            this.event({ e: 'boom', x: Math.round(h.x), y: Math.round(h.y), r: h.r });
            done = true;
          }
          break;
        case 'stack':
          if (h.t >= h.warn) {
            const alive = this.alivePlayers();
            const inside = alive.filter(p => Math.hypot(p.x - h.x, p.y - h.y) < h.r);
            const total = h.dmg * Math.max(1, alive.length);
            if (inside.length === 0) {
              // 誰も受けなかった → 全員に大ダメージ
              for (const p of alive) this.hurt(p, total * 0.6, true);
            } else {
              for (const p of inside) this.hurt(p, total / inside.length, true);
            }
            this.event({ e: 'boom', x: Math.round(h.x), y: Math.round(h.y), r: h.r });
            this.shake(8);
            done = true;
          }
          break;
        case 'wave': {
          if (h.t >= h.warn) {
            const R = h.r + (h.t - h.warn) * h.speed * this.diffCfg.speed;
            h.R = R;
            for (const p of players) {
              if (p.down || h.hit.has(p.id) || p.inv > 0) continue;
              const d = Math.hypot(p.x - h.x, p.y - h.y);
              if (Math.abs(d - R) < h.thick / 2 + C.PLAYER.r * 0.6) { h.hit.add(p.id); this.hurt(p, h.dmg); }
            }
            if (R > 2000) done = true;
          }
          break;
        }
        case 'beam': {
          if (h.t >= h.warn) {
            h.a += h.av * dt;
            const x2 = h.x + Math.cos(h.a) * h.len, y2 = h.y + Math.sin(h.a) * h.len;
            for (const p of players) {
              if (p.down || p.inv > 0) continue;
              if (distSeg(p.x, p.y, h.x, h.y, x2, y2) < h.w / 2 + C.PLAYER.r * 0.6) this.hurt(p, h.dmg);
            }
            if (h.t >= h.warn + h.active) done = true;
          }
          break;
        }
      }
      if (!done) keep.push(h);
    }
    this.hazards = keep;
  }

  sendSnapshot() {
    const snap = { t: 's', time: +this.time.toFixed(3), st: this.state };
    if (this.state === 'fight' || this.spawned.length || this.removed.length) {
      snap.ps = this.spawned.map(pr => [pr.id, Math.round(pr.x), Math.round(pr.y), Math.round(pr.vx), Math.round(pr.vy), pr.r, pr.kind, +pr.life.toFixed(2), +pr.t0.toFixed(3), pr.enemy ? 1 : 0, pr.color || 0]);
      snap.rm = this.removed;
    }
    if (this.state === 'fight') {
      const b = this.boss;
      snap.phase = this.phase;
      snap.boss = {
        x: Math.round(b.x), y: Math.round(b.y), hp: Math.ceil(b.hp), mhp: b.maxHp, sp: +b.spin.toFixed(2),
        sh: this.minions.length > 0 && this.phase >= 2 ? 1 : 0, ch: b.charging ? 1 : 0, en: b.enraged ? 1 : 0,
      };
      snap.enr = Math.max(0, C.PHASES[this.phase].enrage - this.phaseTime);
      snap.pl = [...this.players.values()].map(p => [p.id, Math.round(p.x), Math.round(p.y), +p.a.toFixed(2), Math.ceil(p.hp), this.maxHp(p), p.down ? 1 : 0, +p.rev.toFixed(2), p.inv > 0 ? 1 : 0, p.weapon, p.firing ? 1 : 0]);
      snap.mi = this.minions.map(m => [m.id, Math.round(m.x), Math.round(m.y), Math.ceil(m.hp), m.mhp]);
      snap.hz = this.hazards.map(h => ({
        id: h.id, k: h.k, x: Math.round(h.x), y: Math.round(h.y), r: h.r, a: h.a != null ? +h.a.toFixed(3) : undefined,
        len: h.len, w: h.w, p: +(Math.min(1, h.t / h.warn)).toFixed(3), on: h.t >= h.warn ? 1 : 0, R: h.R ? Math.round(h.R) : undefined,
        th: h.thick, f: h.follow, nk: h.nuke ? 1 : 0,
      }));
    }
    if (this.events.length) snap.ev = this.events;
    this.broadcast(snap);
    this.spawned = [];
    this.removed = [];
    this.events = [];
  }
}

module.exports = { Room };
