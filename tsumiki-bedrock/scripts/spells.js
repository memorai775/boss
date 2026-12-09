// 役職の わざ（21こ）
import { system, ItemStack } from '@minecraft/server';
import { DATA } from './data.js';
import * as U from './util.js';
import { job, lv, JOBS } from './player.js';
import { herb } from './quests.js';

const SP = Object.fromEntries(DATA.spells.map((s) => [s.id, s]));
const cooldown = new Map(); // プレイヤーid -> この tick まで 使えない

const power = (p, base) => {
  const l = Math.floor(lv(p) / 2);
  return base + l + (job(p) === 2 ? l : 0);
};
const eye = (p) => p.getHeadLocation();
const flat = (p) => { const v = p.getViewDirection(); const n = Math.hypot(v.x, v.z) || 1; return { x: v.x / n, y: 0, z: v.z / n }; };

// 視線の 先へ 1歩ずつ 進む。敵か 壁に 当たった 場所を かえす（pierce なら 通りぬけて 全員に onEnemy）
/** @param {any} p @param {{steps?: number, step?: number, hitR?: number, draw?: (q: any) => void, pierce?: boolean, onEnemy?: (e: any) => void}} [o] */
function ray(p, { steps = 40, step = 0.7, hitR = 2.2, draw, pierce = false, onEnemy } = {}) {
  const d = p.dimension, v = p.getViewDirection();
  let pos = U.add(eye(p), v);
  const hit = new Set();
  for (let i = 0; i < steps; i++) {
    draw?.(pos);
    const es = hitList(p, d, pos, pierce ? 2.2 : hitR);
    if (pierce) { for (const e of es) if (!hit.has(e.id)) { hit.add(e.id); onEnemy?.(e); } }
    else if (es.length) return pos;
    if (!U.passable(d, pos)) return pos;
    pos = U.add(pos, U.mul(v, step));
  }
  return pos;
}
// 当たる 相手：魔物と、使った 本人 以外の プレイヤー（友だちにも 当たる）
function hitList(p, d, c, r) {
  const list = U.enemies(d, c, r);
  try { for (const q of U.targets(d, c, r)) if (!U.valid(p) || q.id !== p.id) list.push(q); } catch { }
  return list;
}
const dmgAll = (p, c, r, n, more) => { for (const e of hitList(p, p.dimension, c, r * 1.3)) { U.hurt(e, n, p); more?.(e); } };

const S = {
  // ---------------- まほうつかい
  fire(p) {
    const d = p.dimension, n = power(p, 7);
    U.psound(p, 'mob.blaze.shoot', 1, 1.1);
    const at = ray(p, { steps: 48, draw: (q) => { U.fx(d, 'minecraft:basic_flame_particle', q); if (Math.random() < 0.3) U.fx(d, 'minecraft:lava_particle', q); } });
    U.fx(d, 'minecraft:large_explosion', at);
    U.fxn(d, 'minecraft:basic_flame_particle', at, 0.8, 0.8, 0.8, 30);
    U.sound(d, 'random.explode', at, 0.8, 1.4);
    dmgAll(p, at, 2.8, n, (e) => U.fire(e, 3));
  },
  thunder(p) {
    const d = p.dimension, n = power(p, 12);
    U.sound(d, 'mob.evocation_illager.cast_spell', p.location, 1, 1.2);
    const at = ray(p, { steps: 40, step: 1, draw: (q) => U.fx(d, 'minecraft:electric_spark_particle', q) });
    bolt(d, at);
    const es = hitList(p, d, at, 10.8).sort((a, b) => U.dist(a.location, at) - U.dist(b.location, at)).slice(0, 4);
    for (const e of es) { bolt(d, e.location); U.hurt(e, n, p); U.effect(e, 'slowness', 2, 3); }
  },
  meteor(p) {
    const d = p.dimension, n = power(p, 16);
    U.sound(d, 'mob.wither.shoot', p.location, 1, 0.6);
    for (const q of d.getPlayers({ location: p.location, maxDistance: 40 })) U.title(q, '', '§6空から炎が降り注ぐ！', 40);
    const at = ray(p, { steps: 36, step: 1, draw: (q) => U.fx(d, 'minecraft:basic_flame_particle', q) });
    for (let i = 0; i < 6; i++) {
      const c = { x: at.x + (Math.random() * 10 - 5), y: at.y, z: at.z + (Math.random() * 10 - 5) };
      const gy = U.ground(d, Math.floor(c.x), Math.floor(c.z));
      if (gy !== undefined && Math.abs(gy - at.y) < 12) c.y = gy + 1;
      U.later(i * 4, () => meteorOne(p, d, c, n));
    }
    U.later(26, () => { U.fx(d, 'minecraft:huge_explosion_emitter', at); dmgAll(p, at, 6, n); });
  },
  // ---------------- そうりょ
  heal(p) {
    const d = p.dimension, c = p.location;
    for (const q of d.getPlayers({ location: c, maxDistance: 12 })) {
      U.effect(q, 'instant_health', 0.05, lv(p) >= 10 ? 1 : 0);
      U.effect(q, 'regeneration', 5, 0);
      U.fxn(d, 'minecraft:heart_particle', U.add(q.location, U.v3(0, 2, 0)), 0.4, 0.3, 0.4, 5);
    }
    U.fxn(d, 'minecraft:totem_particle', U.add(c, U.v3(0, 1, 0)), 0.6, 1, 0.6, 40);
    U.ringFx(d, 'minecraft:villager_happy', c, 3, 0.2, 20);
    U.sound(d, 'chime.amethyst_block', c, 1, 1);
    U.sound(d, 'random.totem', c, 0.3, 1.6);
  },
  guard(p) {
    const d = p.dimension, c = p.location;
    for (const q of d.getPlayers({ location: c, maxDistance: 12 })) {
      U.effect(q, 'resistance', 20, 1);
      U.effect(q, 'absorption', 20, 1);
      U.fxn(d, 'minecraft:enchanting_table_particle', U.add(q.location, U.v3(0, 1, 0)), 0.5, 1, 0.5, 40);
    }
    U.ringFx(d, 'minecraft:glow_particle', c, 2.2, 0.2, 24);
    U.ringFx(d, 'minecraft:glow_particle', c, 2.2, 1.2, 24);
    U.ringFx(d, 'minecraft:endrod', c, 2.2, 2.2, 16);
    U.sound(d, 'beacon.activate', c, 1, 1.4);
  },
  holy(p) {
    const d = p.dimension, n = power(p, 14);
    for (const e of hitList(p, d, p.location, 13.5)) {
      U.column(d, ['minecraft:endrod', 'minecraft:glow_particle'], e.location, 10, false);
      U.hurt(e, U.isUndead(e) ? n * 2 : n, p);
    }
    U.fxn(d, 'minecraft:endrod', U.add(p.location, U.v3(0, 1, 0)), 1, 1, 1, 40);
    U.sound(d, 'beacon.power', p.location, 1, 1.6);
    U.sound(d, 'firework.twinkle', p.location, 1, 1);
  },
  // ---------------- せんし
  spin(p) {
    const d = p.dimension, c = p.location;
    dmgAll(p, c, 4.2, power(p, 7));
    U.fxn(d, 'minecraft:critical_hit_emitter', U.add(c, U.v3(0, 1, 0)), 2, 0.4, 2, 8);
    U.ringFx(d, 'minecraft:white_smoke_particle', c, 2.6, 1, 14);
    U.sound(d, 'game.player.attack.strong', c, 1, 0.8);
  },
  warcry(p) {
    const d = p.dimension, c = p.location;
    U.effect(p, 'strength', 15, 0);
    U.effect(p, 'resistance', 15, 0);
    for (const e of U.enemies(d, c, 12)) {  // 雄叫びは 魔物だけ
      U.effect(e, 'weakness', 10, 1); U.effect(e, 'slowness', 3, 2);
      U.fxn(d, 'minecraft:villager_angry', U.add(e.location, U.v3(0, 1.5, 0)), 0.3, 0.3, 0.3, 3);
    }
    U.fx(d, 'minecraft:sonic_explosion', U.add(c, U.v3(0, 1, 0)));
    U.ringDust(d, [1, 0.45, 0], c, 3, 0.5, 24);
    U.sound(d, 'mob.ravager.roar', c, 1, 1.1);
  },
  quake(p) {
    const d = p.dimension, n = power(p, 13), f = flat(p), hit = new Set();
    U.sound(d, 'random.explode', p.location, 1, 0.5);
    const start = U.add(p.location, U.mul(f, 1.5));
    for (let i = 0; i < 12; i++) {
      U.later(i, () => {
        const c = U.add(start, U.mul(f, i));
        U.fxn(d, 'minecraft:falling_dust_gravel_particle', U.add(c, U.v3(0, 0.3, 0)), 0.6, 0.2, 0.6, 10);
        U.fx(d, 'minecraft:explosion_particle', c);
        U.fx(d, 'minecraft:lava_particle', c);
        for (const e of hitList(p, d, c, 3.0)) {
          if (hit.has(e.id)) continue;
          hit.add(e.id); U.hurt(e, n, p); U.effect(e, 'levitation', 1, 4);
        }
      });
    }
  },
  // ---------------- かりゅうど
  pierce(p) {
    const d = p.dimension, n = power(p, 8);
    U.sound(d, 'random.bow', p.location, 1, 0.6);
    U.sound(d, 'firework.blast', p.location, 0.6, 1.4);
    ray(p, { steps: 56, pierce: true, draw: (q) => { U.fx(d, 'minecraft:basic_crit_particle', q); U.fx(d, 'minecraft:endrod', q); },
      onEnemy: (e) => { U.hurt(e, n, p); U.fxn(d, 'minecraft:critical_hit_emitter', U.add(e.location, U.v3(0, 1, 0)), 0.3, 0.5, 0.3, 2); } });
  },
  wind(p) {
    const d = p.dimension, c = p.location;
    U.effect(p, 'speed', 10, 2);
    U.effect(p, 'jump_boost', 10, 1);
    U.fx(d, 'minecraft:wind_explosion_emitter', U.add(c, U.v3(0, 0.5, 0)));
    U.ringFx(d, 'minecraft:white_smoke_particle', c, 1.6, 0.1, 16);
    U.sound(d, 'wind_charge.burst', c, 1, 1.2);
  },
  rain(p) {
    const d = p.dimension, n = power(p, 9);
    U.sound(d, 'random.bow', p.location, 1, 0.5);
    const at = ray(p, { steps: 36, step: 1, draw: (q) => U.fx(d, 'minecraft:basic_crit_particle', q) });
    for (let i = 0; i < 10; i++) {
      const c = { x: at.x + Math.random() * 8 - 4, y: at.y, z: at.z + Math.random() * 8 - 4 };
      U.later(i * 2, () => { U.column(d, ['minecraft:basic_crit_particle', 'minecraft:magic_critical_hit_emitter'], c, 14, false); U.fx(d, 'minecraft:explosion_particle', c); });
    }
    U.later(10, () => { dmgAll(p, at, 5, n); U.sound(d, 'random.bowhit', at, 1, 0.8); U.sound(d, 'firework.large_blast', at, 0.6, 1.2); });
  },
  // ---------------- まものつかい
  wolves(p) { pets(p, 'minecraft:wolf', '§a仲間の狼', 2, 1.5, 900); U.sound(p.dimension, 'mob.wolf.bark', p.location, 1, 1); },
  golem(p) {
    const d = p.dimension, f = flat(p);
    const at = U.add(p.location, U.mul(f, 2));
    try {
      const g = d.spawnEntity('minecraft:iron_golem', at, { spawnEvent: 'minecraft:from_player' });
      g.nameTag = '§f仲間のゴーレム';
      petTimer(g, 1200);
    } catch { }
    U.fx(d, 'minecraft:huge_explosion_emitter', U.add(at, U.v3(0, 1, 0)));
    U.sound(d, 'mob.irongolem.repair', at, 1, 0.6);
    U.sound(d, 'random.anvil_land', at, 0.6, 0.6);
  },
  stampede(p) {
    const d = p.dimension, n = power(p, 10), c = p.location;
    pets(p, 'minecraft:wolf', '§6獣の群れ', 6, 2.5, 900);
    for (const e of hitList(p, d, c, 10.8)) { U.hurt(e, n, p); U.effect(e, 'levitation', 1, 2); }
    U.ringDust(d, [0.9, 0.7, 0.2], c, 4, 0.3, 28);
    U.fxn(d, 'minecraft:falling_dust_gravel_particle', U.add(c, U.v3(0, 0.3, 0)), 4, 0.2, 4, 40);
    U.sound(d, 'mob.wolf.growl', c, 1, 0.8);
    U.sound(d, 'mob.ravager.roar', c, 0.6, 1.4);
  },
  // ---------------- とうぞく
  shadow(p) {
    const d = p.dimension, n = power(p, 7), f = flat(p), hit = new Set();
    U.fxn(d, 'minecraft:basic_smoke_particle', U.add(p.location, U.v3(0, 1, 0)), 0.3, 0.6, 0.3, 20);
    U.sound(d, 'mob.endermen.portal', p.location, 1, 1.4);
    let pos = U.add(p.location, f), last = p.location;
    for (let i = 0; i < 8; i++) {
      if (!U.passable(d, pos) || !U.passable(d, U.add(pos, U.v3(0, 1, 0)))) break;
      U.fxn(d, 'minecraft:basic_portal_particle', U.add(pos, U.v3(0, 1, 0)), 0.2, 0.5, 0.2, 4);
      for (const e of hitList(p, d, pos, 2.4)) if (!hit.has(e.id)) { hit.add(e.id); U.hurt(e, n, p); }
      last = pos;
      pos = U.add(pos, f);
    }
    try { p.teleport(last); } catch { }
    U.fxn(d, 'minecraft:portal_reverse_particle', U.add(last, U.v3(0, 1, 0)), 0.3, 0.6, 0.3, 30);
  },
  vanish(p) {
    const d = p.dimension;
    U.effect(p, 'invisibility', 15, 0);
    U.effect(p, 'speed', 15, 1);
    U.fxn(d, 'minecraft:basic_smoke_particle', U.add(p.location, U.v3(0, 1, 0)), 0.8, 1, 0.8, 60);
    U.fxn(d, 'minecraft:ink_emitter', U.add(p.location, U.v3(0, 1, 0)), 0.6, 0.8, 0.6, 5);
    U.sound(d, 'mob.evocation_illager.prepare_attack', p.location, 1, 1.4);
  },
  steal(p) {
    const d = p.dimension, n = power(p, 15);
    U.sound(d, 'game.player.attack.strong', p.location, 1, 1.2);
    const at = ray(p, { steps: 6, step: 0.8, draw: (q) => U.fx(d, 'minecraft:magic_critical_hit_emitter', q) });
    const e = U.enemies(d, at, 2.5)[0];
    if (!e) { U.bar(p, '§7盗める相手がいない'); return; }
    U.hurt(e, n, p);
    const loot = pickLoot(STEAL);
    d.spawnItem(loot, U.add(e.location, U.v3(0, 1, 0)));
    U.fxn(d, 'minecraft:totem_particle', U.add(e.location, U.v3(0, 1, 0)), 0.3, 0.4, 0.3, 20);
    U.sound(d, 'random.pop', e.location, 1, 0.6);
    U.sound(d, 'note.bell', e.location, 1, 1.6);
    U.msg(p, '§6何かを盗んだ！');
  },
  // ---------------- りゅうきし
  dbreath(p) {
    const d = p.dimension, n = power(p, 6), v = p.getViewDirection(), hit = new Set();
    U.sound(d, 'mob.enderdragon.growl', p.location, 0.5, 1.3);
    U.sound(d, 'item.firecharge.use', p.location, 1, 0.8);
    let pos = U.add(eye(p), v);
    for (let k = 1; k <= 10; k++) {
      const r = 0.6 + k * 0.28;
      U.fxn(d, 'minecraft:basic_flame_particle', pos, r * 0.35, r * 0.35, r * 0.35, 4 + k);
      U.fx(d, 'minecraft:lava_particle', pos);
      for (const e of hitList(p, d, pos, r * 1.35)) if (!hit.has(e.id)) { hit.add(e.id); U.hurt(e, n, p); U.fire(e, 4); }
      if (!U.passable(d, pos)) break;
      pos = U.add(pos, U.mul(v, 0.9));
    }
  },
  dive(p) {
    const d = p.dimension, n = power(p, 12), v = p.getViewDirection();
    U.sound(d, 'mob.enderdragon.flap', p.location, 1, 1);
    U.fxn(d, 'minecraft:white_smoke_particle', p.location, 0.6, 0.2, 0.6, 20);
    const at = ray(p, { steps: 20, step: 1, draw: (q) => { U.fx(d, 'minecraft:basic_flame_particle', q); U.fx(d, 'minecraft:blue_flame_particle', q); } });
    try { p.teleport(U.add(at, U.mul(v, -1))); } catch { }
    U.fx(d, 'minecraft:huge_explosion_emitter', at);
    U.fxn(d, 'minecraft:basic_flame_particle', at, 1.5, 0.3, 1.5, 50);
    U.ringFx(d, 'minecraft:blue_flame_particle', at, 3, 0.2, 24);
    U.sound(d, 'random.explode', at, 1, 0.7);
    for (const e of hitList(p, d, at, 5.4)) { U.hurt(e, n, p); U.effect(e, 'levitation', 1, 2); }
  },
  tornado(p) {
    const d = p.dimension, c = U.add(p.location, U.mul(flat(p), 3));
    U.sound(d, 'mob.blaze.breathe', c, 1, 0.5);
    U.sound(d, 'item.trident.thunder', c, 0.6, 1.6);
    let t = 0;
    const id = system.runInterval(() => {
      try {
        t++;
        const ph = t % 8;
        for (let l = 0; l < 12; l++) {
          const a = (ph * 45 + l * 50) * Math.PI / 180, r = 0.6 + l * 0.28;
          U.fx(d, 'minecraft:basic_flame_particle', { x: c.x + r * Math.cos(a), y: c.y + l * 0.6, z: c.z + r * Math.sin(a) });
          U.fx(d, 'minecraft:basic_flame_particle', { x: c.x - r * Math.cos(a), y: c.y + l * 0.6, z: c.z - r * Math.sin(a) });
          if (l % 3 === 0) U.fx(d, 'minecraft:lava_particle', { x: c.x + r * Math.cos(a), y: c.y + l * 0.6, z: c.z + r * Math.sin(a) });
        }
        if (ph === 0) {
          for (const e of hitList(p, d, c, 6.1)) { U.hurt(e, 5, U.valid(p) ? p : undefined); U.fire(e, 3); U.effect(e, 'levitation', 1, 1); }
          U.sound(d, 'mob.blaze.shoot', c, 0.6, 0.6);
        }
      } catch { t = 999; }
      if (t >= 120) system.clearRun(id);
    }, 1);
  },
};

function bolt(d, at) {
  U.column(d, ['minecraft:endrod', 'minecraft:electric_spark_particle'], at, 12);
  U.fx(d, 'minecraft:sparkler_emitter', U.add(at, U.v3(0, 0.5, 0)));
  U.fx(d, 'minecraft:large_explosion', at);
  U.sound(d, 'ambient.weather.thunder', at, 0.6, 1.3);
}
function meteorOne(p, d, c, n) {
  const from = { x: c.x + 7, y: c.y + 18, z: c.z + 4 };
  for (let i = 0; i <= 22; i++) {
    const k = i / 22, q = { x: from.x + (c.x - from.x) * k, y: from.y + (c.y - from.y) * k, z: from.z + (c.z - from.z) * k };
    U.fxn(d, 'minecraft:basic_flame_particle', q, 0.25, 0.25, 0.25, 3);
    if (i % 3 === 0) U.fx(d, 'minecraft:basic_smoke_particle', q);
  }
  U.fx(d, 'minecraft:huge_explosion_emitter', c);
  U.fxn(d, 'minecraft:basic_flame_particle', U.add(c, U.v3(0, 0.5, 0)), 0.6, 0.4, 0.6, 30);
  U.fxn(d, 'minecraft:lava_particle', c, 1, 0.3, 1, 8);
  U.sound(d, 'random.explode', c, 1, 0.7);
  if (U.valid(p)) dmgAll(p, c, 3, n);
}

// ---------------- なかまの けもの
function petTimer(e, ticks) {
  U.later(ticks, () => {
    if (!U.valid(e)) return;
    U.fxn(e.dimension, 'minecraft:white_smoke_particle', U.add(e.location, U.v3(0, 0.6, 0)), 0.4, 0.4, 0.4, 15);
    e.remove();
  });
}
function pets(p, id, name, n, spread, ticks) {
  const d = p.dimension;
  for (let i = 0; i < n; i++) {
    const a = 2 * Math.PI * i / n;
    const at = { x: p.location.x + spread * Math.cos(a), y: p.location.y, z: p.location.z + spread * Math.sin(a) };
    try {
      const w = d.spawnEntity(id, at, { spawnEvent: 'minecraft:spawn_wild_adult' });
      w.getComponent('minecraft:tameable')?.tame(p);
      w.nameTag = name;
      U.fxn(d, 'minecraft:white_smoke_particle', U.add(at, U.v3(0, 0.6, 0)), 0.4, 0.4, 0.4, 10);
      petTimer(w, ticks);
    } catch { }
  }
}

// ---------------- ぬすむ の 中身
const STEAL = [['minecraft:emerald', 1, 3, 10], ['minecraft:gold_ingot', 1, 2, 6], ['minecraft:iron_ingot', 1, 3, 8],
  ['minecraft:diamond', 1, 1, 1], ['herb', 1, 1, 4], ['minecraft:arrow', 4, 8, 5]];
function pickLoot(table) {
  let w = table.reduce((s, x) => s + x[3], 0) * Math.random();
  for (const [id, a, b, wt] of table) {
    w -= wt;
    if (w <= 0) return id === 'herb' ? herb(1) : new ItemStack(id, U.rand(a, b));
  }
  return new ItemStack('minecraft:emerald', 1);
}

// ---------------------------------------------------------------- 発動
// 技ごとの 魔法陣：色・模様・出し方（front=前に 重ねて 3枚、ground=足もとに 大きく、both=両方）
const CIRCLE = {
  fire: [[1, 0.45, 0.1], 0, 'front'], thunder: [[1, 0.95, 0.35], 2, 'front'], meteor: [[1, 0.3, 0.05], 0, 'both'],
  heal: [[0.45, 1, 0.55], 1, 'ground'], guard: [[0.5, 0.85, 1], 2, 'ground'], holy: [[1, 0.95, 0.6], 1, 'both'],
  spin: [[0.9, 0.9, 1], 2, 'ground'], warcry: [[1, 0.5, 0.1], 2, 'ground'], quake: [[0.85, 0.6, 0.3], 0, 'ground'],
  pierce: [[0.6, 1, 0.6], 2, 'front'], wind: [[0.75, 1, 0.95], 1, 'ground'], rain: [[0.6, 1, 0.6], 0, 'both'],
  wolves: [[0.6, 0.9, 0.4], 1, 'ground'], golem: [[0.8, 0.85, 0.9], 2, 'ground'], stampede: [[0.6, 0.9, 0.4], 0, 'both'],
  shadow: [[0.6, 0.3, 1], 1, 'front'], vanish: [[0.55, 0.3, 0.9], 1, 'ground'], steal: [[1, 0.85, 0.3], 2, 'front'],
  dbreath: [[1, 0.35, 0.1], 0, 'front'], dive: [[1, 0.4, 0.15], 2, 'ground'], tornado: [[1, 0.3, 0.05], 0, 'both'],
};
function castCircle(p, sid) {
  const c = CIRCLE[sid];
  if (!c) return;
  const [col, kind, mode] = c, d = p.dimension;
  if (mode !== 'front') U.magicCircle(d, U.add(p.location, U.v3(0, 0.08, 0)), U.v3(0, 1, 0), mode === 'both' ? 6 : 4.5, col, kind, 1.6, 50);
  if (mode !== 'ground') {
    const v = p.getViewDirection(), e = eye(p);
    // 手前に 大きく、奥へ 小さく 重ねる
    [[2.0, 2.6, 0], [3.6, 1.9, 1], [5.2, 1.3, 2]].forEach(([dd, size, k], i) =>
      U.later(i * 2, () => U.magicCircle(d, U.add(e, U.mul(v, dd)), v, size, col, (kind + k) % 3, 1.2 - i * 0.15, i % 2 ? -120 : 120)));
  }
}

export function cast(p, sid) {
  const s = SP[sid];
  if (!s) return;
  if (job(p) !== s.job) return;
  const cat = `tsumiki_sp_${sid}`;
  let left = 0;
  try { left = p.getItemCooldown(cat); } catch { }
  if (left > 0 || (cooldown.get(p.id + sid) ?? 0) > system.currentTick) return;
  const mp = U.get(p, 'mp', 0);
  if (mp < s.mp) { try { p.playSound('note.bass', { volume: 0.6 }); } catch { } return; }
  U.set(p, 'mp', mp - s.mp);
  cooldown.set(p.id + sid, system.currentTick + s.cd);
  // 手に 持っている 技の 道具に 待ち時間の くもりを かける（クロスボウや エンダーパールと 同じ 表示）
  try { p.startItemCooldown(cat, s.cd); } catch { }
  castCircle(p, sid);
  try { S[sid](p); } catch (e) { console.warn(`[つみき] 技 ${sid}: ${e}`); }
}
