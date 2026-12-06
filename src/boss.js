// ボスAI: フェーズごとの攻撃パターンとタイムライン
const { ARENA, BOSS } = require('./config');

const rand = (a, b) => a + Math.random() * (b - a);
const TAU = Math.PI * 2;

// フェーズごとの攻撃プール [攻撃名, 重み]
const POOLS = [
  [['fan', 3], ['ring', 3], ['bombs', 2], ['charge', 1]],
  [['fan', 2], ['spiral', 3], ['wave', 2], ['charge', 2], ['bombs', 1], ['spread', 1.5]],
  [['beams', 3], ['ring', 2], ['fan', 2], ['stack', 2], ['wave', 1.5], ['bombs', 1], ['summon', 1]],
  [['spiral', 2], ['beams', 2], ['wave', 2], ['charge', 2], ['meteor', 2], ['stack', 1.5], ['spread', 1.5], ['summon', 1], ['fan', 1]],
];

// 並行して走る「ギミック」系（ボスはすぐ次の攻撃に移る）
const PARALLEL = new Set(['spread', 'stack']);

class Boss {
  constructor(g, phase, maxHp) {
    this.g = g;
    this.phase = phase;
    this.x = ARENA.w / 2;
    this.y = 260;
    this.r = BOSS.r;
    this.hp = maxHp;
    this.maxHp = maxHp;
    this.timers = [];
    this.busy = 0;
    this.cd = 2.2; // 登場演出
    this.last = null;
    this.lastParallel = -99;
    this.lastSummon = -99;
    this.locked = false; // 移動停止中
    this.charging = null;
    this.moveTarget = { x: this.x, y: this.y };
    this.moveTimer = 0;
    this.spin = 0;
    this.enraged = false;
    this.contactDmg = BOSS.contactDmg;
    if (phase === 2) this.after(1.0, () => this.summon());
  }

  get diff() { return this.g.diffCfg; }

  after(delay, fn) {
    this.timers.push({ t: this.g.time + delay, fn });
  }

  clearTimers() { this.timers = []; }

  update(dt) {
    const g = this.g;
    // タイマー実行
    if (this.timers.length) {
      const due = this.timers.filter(t => t.t <= g.time);
      if (due.length) {
        this.timers = this.timers.filter(t => t.t > g.time);
        for (const t of due) t.fn();
      }
    }

    this.spin += dt * (this.enraged ? 3 : 0.8 + this.phase * 0.3);

    // 突進
    if (this.charging) {
      const c = this.charging;
      this.x += c.vx * dt;
      this.y += c.vy * dt;
      c.t -= dt;
      const m = this.r;
      if (c.t <= 0 || this.x < m || this.x > ARENA.w - m || this.y < m || this.y > ARENA.h - m) {
        this.x = Math.min(ARENA.w - m, Math.max(m, this.x));
        this.y = Math.min(ARENA.h - m, Math.max(m, this.y));
        this.charging = null;
        this.contactDmg = BOSS.contactDmg;
        this.burstRing(14 + this.phase * 2, 200, rand(0, TAU), 'orb');
        g.shake(10);
      }
    } else if (!this.locked) {
      this.moveTimer -= dt;
      if (this.moveTimer <= 0) {
        this.moveTarget = { x: rand(260, ARENA.w - 260), y: rand(180, ARENA.h - 220) };
        this.moveTimer = rand(2.5, 4.5);
      }
      const dx = this.moveTarget.x - this.x, dy = this.moveTarget.y - this.y;
      const d = Math.hypot(dx, dy);
      const sp = 80 + this.phase * 15;
      if (d > 2) {
        this.x += dx / d * Math.min(d, sp * dt);
        this.y += dy / d * Math.min(d, sp * dt);
      }
    }

    if (this.enraged) return;

    if (this.busy > 0) { this.busy -= dt; return; }
    this.cd -= dt * this.diff.rate;
    if (this.cd > 0) return;

    const name = this.pick();
    const dur = this[name]();
    this.last = name;
    if (PARALLEL.has(name)) {
      this.lastParallel = g.time;
      this.busy = 0.3;
      this.cd = 0.2;
    } else {
      this.busy = dur;
      this.cd = Math.max(0.35, 1.25 - this.phase * 0.2);
    }
  }

  pick() {
    const g = this.g;
    let pool = POOLS[this.phase].filter(([n]) => {
      if (n === this.last) return false;
      if (PARALLEL.has(n) && g.time - this.lastParallel < 7) return false;
      if (n === 'summon' && (g.minions.length > 0 || g.time - this.lastSummon < 14)) return false;
      if (n === 'stack' && g.alivePlayers().length < 1) return false;
      return true;
    });
    if (!pool.length) pool = [['fan', 1]];
    const total = pool.reduce((s, p) => s + p[1], 0);
    let r = Math.random() * total;
    for (const [n, w] of pool) { r -= w; if (r <= 0) return n; }
    return pool[0][0];
  }

  target() {
    const alive = this.g.alivePlayers();
    if (!alive.length) return { x: ARENA.w / 2, y: ARENA.h / 2 };
    return alive[Math.floor(Math.random() * alive.length)];
  }

  shoot(angle, speed, r = 9, kind = 'orb', dmg = 18, x = this.x, y = this.y) {
    this.g.spawnEnemyBullet(x, y, angle, speed, r, dmg, kind);
  }

  burstRing(count, speed, off, kind = 'orb', dmg = 18) {
    for (let i = 0; i < count; i++) this.shoot(off + (i / count) * TAU, speed, 9, kind, dmg);
  }

  // ---- 攻撃パターン ----
  fan() {
    const reps = 3 + (this.phase >= 2 ? 1 : 0);
    const count = 5 + this.phase;
    const spread = 0.5 + this.phase * 0.06;
    for (let k = 0; k < reps; k++) {
      this.after(k * 0.28, () => {
        for (const p of this.g.alivePlayers()) {
          const a = Math.atan2(p.y - this.y, p.x - this.x);
          for (let i = 0; i < count; i++) {
            this.shoot(a + (i / (count - 1) - 0.5) * spread, 330 + this.phase * 25, 8, 'needle', 16);
          }
        }
      });
    }
    return reps * 0.28 + 0.7;
  }

  ring() {
    const reps = 3 + (this.phase >= 3 ? 1 : 0);
    const count = 22 + this.phase * 4;
    const base = rand(0, TAU);
    for (let k = 0; k < reps; k++) {
      this.after(k * 0.5, () => this.burstRing(count, 210 + this.phase * 20, base + (k % 2) * (Math.PI / count), 'orb', 18));
    }
    return reps * 0.5 + 0.8;
  }

  bombs() {
    const waves = 3 + (this.phase >= 2 ? 1 : 0);
    for (let k = 0; k < waves; k++) {
      this.after(k * 0.65, () => {
        for (const p of this.g.alivePlayers()) {
          this.g.addHazard({ k: 'circle', x: p.x, y: p.y, r: 85, warn: 1.1, dmg: 30 });
        }
      });
    }
    return waves * 0.65 + 1.3;
  }

  spiral() {
    const dur = 3.6;
    const arms = this.phase >= 3 ? 4 : 3;
    const step = 0.085;
    const dir = Math.random() < 0.5 ? 1 : -1;
    const off = rand(0, TAU);
    for (let t = 0; t < dur; t += step) {
      this.after(t, () => {
        const base = off + dir * t * 2.1;
        for (let i = 0; i < arms; i++) {
          this.shoot(base + (i / arms) * TAU, 200 + this.phase * 10, 8, 'orb', 16);
          if (this.phase >= 3) this.shoot(-base + (i / arms) * TAU + 0.3, 150, 7, 'needle', 14);
        }
      });
    }
    return dur + 0.6;
  }

  wave() {
    const n = this.phase >= 3 ? 2 : 1;
    this.locked = true;
    for (let k = 0; k < n; k++) {
      this.after(k * 1.15, () => {
        this.g.addHazard({ k: 'wave', x: this.x, y: this.y, r: this.r, warn: 0.95, speed: 430, thick: 30, dmg: 35 });
      });
    }
    this.after(1.0 + n * 1.15, () => { this.locked = false; });
    return 1.8 + n * 1.15;
  }

  charge() {
    const times = this.phase >= 3 ? 3 : this.phase >= 1 ? 2 : 1;
    this.locked = true;
    let t = 0;
    for (let k = 0; k < times; k++) {
      this.after(t, () => {
        const p = this.target();
        const a = Math.atan2(p.y - this.y, p.x - this.x);
        this.g.addHazard({ k: 'line', x: this.x, y: this.y, a, len: 1900, w: this.r * 2, warn: 0.85, dmg: 0 });
        this.after(0.85, () => {
          const sp = 1500 * this.diff.speed;
          this.charging = { vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, t: 1.6 };
          this.contactDmg = 45;
          this.g.shake(6);
        });
      });
      t += 1.75;
    }
    this.after(t, () => { this.locked = false; });
    return t + 0.3;
  }

  spread() {
    for (const p of this.g.alivePlayers()) {
      this.g.addHazard({ k: 'spread', x: p.x, y: p.y, r: 95, warn: 3.3, dmg: 32, follow: p.id });
    }
    return 0.5;
  }

  stack() {
    const p = this.target();
    if (!p.id) return 0.5;
    this.g.addHazard({ k: 'stack', x: p.x, y: p.y, r: 115, warn: 4.5, dmg: 65, follow: p.id });
    return 0.5;
  }

  summon() {
    this.lastSummon = this.g.time;
    const n = Math.min(5, Math.max(3, this.g.playerCount() + 1));
    const off = rand(0, TAU);
    for (let i = 0; i < n; i++) this.g.spawnMinion(off + (i / n) * TAU);
    return 1.5;
  }

  beams() {
    const n = this.phase >= 3 ? 4 : 2;
    const dir = Math.random() < 0.5 ? 1 : -1;
    const off = rand(0, TAU);
    this.locked = true;
    const warn = 1.3, active = 3.3;
    for (let i = 0; i < n; i++) {
      this.g.addHazard({
        k: 'beam', x: this.x, y: this.y, a: off + (i / n) * TAU, av: dir * (0.5 + this.phase * 0.04),
        len: 2000, w: 34, warn, active, dmg: 30, anchor: 'boss',
      });
    }
    // ビーム中も少し弾を撒く
    if (this.phase >= 3) {
      for (let t = 0.6; t < warn + active; t += 0.9) this.after(t, () => this.burstRing(12, 160, rand(0, TAU), 'needle', 14));
    }
    this.after(warn + active, () => { this.locked = false; });
    return warn + active + 0.5;
  }

  meteor() {
    for (let w = 0; w < 2; w++) {
      this.after(w * 0.9, () => {
        for (let i = 0; i < 10; i++) {
          this.g.addHazard({ k: 'circle', x: rand(60, ARENA.w - 60), y: rand(60, ARENA.h - 60), r: 75, warn: 1.4, dmg: 30 });
        }
        for (const p of this.g.alivePlayers()) {
          this.g.addHazard({ k: 'circle', x: p.x, y: p.y, r: 75, warn: 1.4, dmg: 30 });
        }
      });
    }
    return 3.0;
  }

  enrage() {
    if (this.enraged) return;
    this.enraged = true;
    this.clearTimers();
    this.locked = true;
    this.charging = null;
    const nuke = () => {
      this.g.addHazard({ k: 'circle', x: ARENA.w / 2, y: ARENA.h / 2, r: 2000, warn: 3.0, dmg: 9999, nuke: true });
      this.after(4.0, nuke);
    };
    nuke();
  }
}

module.exports = { Boss };
