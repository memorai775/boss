// 魔物：ふつうの 敵が 変身する・光る強敵・ひりゅう・オーラ・たおしたときの けいけんち
import { world, EntityDamageCause } from '@minecraft/server';
import { DATA } from './data.js';
import * as U from './util.js';
import { gain } from './player.js';
import { bossTick, isBoss } from './bosses.js';
import { inTown } from './world.js';

// ---------------------------------------------------------------- 名前と 装備
const LOOK = {
  goblin: ['§a§lゴブリン', { mainhand: 'stone_sword' }],
  ghost: ['§7§lさまよう亡霊', { mainhand: 'iron_sword' }],
  knight: ['§f§lほねの騎士', { mainhand: 'iron_sword', offhand: 'shield', head: 'iron_helmet', chest: 'iron_chestplate' }],
  mimic: ['§6§lミミック', { head: 'chest' }],
  mage: ['§5§lやみの魔導士', {}],
  stoneguard: ['§7§lいわの番兵', { head: 'mossy_stone_bricks' }],
  warden_g: ['§b§l古代のまもり手', { head: 'golden_helmet', chest: 'golden_chestplate', mainhand: 'golden_sword' }],
  archer: ['§b§l古代の弓兵', { head: 'golden_helmet', mainhand: 'bow' }],
  thunder: ['§e§lいかずちボム', {}],
  orc: ['§2§lオークの戦士', { mainhand: 'iron_axe' }],
  scorpion: ['§6§lどくサソリ', {}],
  firespirit: ['§c§lほのおの せいれい', {}],
  windspirit: ['§f§lかぜの せいれい', {}],
  darkwitch: ['§5§lくらやみの まじょ', {}],
  bigslime: ['§a§lジャイアントスライム', {}],
  icesoldier: ['§b§lこおりの兵', { head: 'diamond_helmet', mainhand: 'bow' }],
  snowman: ['§f§lゆきだるま兵', { head: 'carved_pumpkin', mainhand: 'snowball' }],
  mummy: ['§e§lミイラ', { head: 'leather_helmet', chest: 'leather_chestplate' }],
  skrider: ['§f§lほねの騎兵', { mainhand: 'bow', head: 'iron_helmet', chest: 'iron_chestplate' }],
  e_fire: ['§6§lほのおの騎士', { head: 'golden_helmet', chest: 'golden_chestplate', mainhand: 'golden_sword' }],
  e_ice: ['§b§lこおりの射手', { head: 'diamond_helmet', mainhand: 'bow' }],
  e_poison: ['§2§lどくぐもの女王', {}],
  wyvern: ['§c§lひりゅう', {}],
  goldslime: ['§6§lきんいろぷるキューブ', {}],
};

export function spawnMon(k, dim, loc, fx = true) {
  let e;
  try { e = dim.spawnEntity(`tsumiki:${k}`, loc); } catch { return undefined; }
  const [name, gear] = LOOK[k] ?? [DATA.mobs[k]?.name ?? k, {}];
  e.nameTag = name;
  U.equipMob(e, gear);
  if (k === 'mimic') U.effect(e, 'invisibility', 99999, 0);
  if (k === 'goldslime') U.effect(e, 'speed', 99999, 2);
  if (k === 'skrider') {
    try {
      const h = dim.spawnEntity('minecraft:skeleton_horse', loc);
      h.getComponent('minecraft:rideable')?.addRider(e);
    } catch { }
  }
  if (k.startsWith('e_')) U.fxn(dim, 'minecraft:totem_particle', U.add(loc, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 20);
  if (fx) U.fxn(dim, 'minecraft:basic_portal_particle', U.add(loc, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 30);
  return e;
}

// ---------------------------------------------------------------- ふつうの 敵が 出たとき（ジャバ版と おなじ 確率）
const ZOMB = ['minecraft:zombie', 'minecraft:husk', 'minecraft:drowned', 'minecraft:zombie_villager_v2'];
const SKEL = ['minecraft:skeleton', 'minecraft:stray', 'minecraft:bogged'];
const SPID = ['minecraft:spider', 'minecraft:cave_spider'];
const CONVERT = {
  'minecraft:zombie': [[8, 13, 'goblin'], [14, 17, 'ghost'], [18, 21, 'orc'], [22, 23, 'darkwitch']],
  'minecraft:skeleton': [[8, 15, 'knight'], [16, 19, 'skrider']],
  'minecraft:creeper': [[8, 12, 'thunder'], [13, 15, 'firespirit'], [16, 18, 'windspirit']],
  'minecraft:spider': [[8, 13, 'scorpion']],
  'minecraft:slime': [[8, 10, 'bigslime']],
};

export function onSpawn(e) {
  const t = e.typeId;
  if (!t.startsWith('minecraft:')) return;
  let fam = false;
  try { fam = e.matches({ families: ['monster'] }); } catch { }
  if (!fam) return;
  if (inTown(e.location)) { e.remove(); return; }  // 町の 中には 魔物は 出ない
  if (e.dimension.id !== 'minecraft:overworld') return;
  let k;
  if (t === 'minecraft:slime' && Math.random() < 0.06) k = 'goldslime';
  else {
    const r = U.rand(1, 100);
    if (r <= 7) k = ZOMB.includes(t) ? 'e_fire' : SKEL.includes(t) ? 'e_ice' : SPID.includes(t) ? 'e_poison' : undefined;
    else k = (CONVERT[t] ?? []).find(([a, b]) => r >= a && r <= b)?.[2];
  }
  if (!k) return;
  const loc = e.location, dim = e.dimension;
  e.remove();
  spawnMon(k, dim, loc, false);
}

// ---------------------------------------------------------------- 吐息（強敵・ひりゅう・ボスで 共用）
const BREATH = {
  fire: { p: ['minecraft:basic_flame_particle', 'minecraft:lava_particle'], dmg: 5, on: (q) => U.fire(q, 3) },
  dragon: { p: ['minecraft:basic_flame_particle', 'minecraft:blue_flame_particle'], dmg: 9, on: (q) => U.fire(q, 4) },
  ice: { p: ['minecraft:snowflake_particle', 'minecraft:endrod'], dmg: 4, cause: EntityDamageCause.freezing, on: (q) => U.effect(q, 'slowness', 3, 2, true) },
  poison: { col: [0.3, 0.9, 0.2], p: ['minecraft:basic_smoke_particle'], dmg: 3, on: (q) => U.effect(q, 'poison', 4, 1, true) },
  soul: { p: ['minecraft:blue_flame_particle', 'minecraft:sculk_soul_particle'], dmg: 6, on: (q) => U.effect(q, 'wither', 3, 0, true) },
};
export function breath(src, kind, n, range) {
  const d = src.dimension;
  const tg = U.targets(d, src.location, range)[0];
  if (!tg) return false;
  const B = BREATH[kind];
  const from = src.getHeadLocation(), to = tg.getHeadLocation();
  const len = U.dist(from, to) || 1;
  const v = { x: (to.x - from.x) / len, y: (to.y - from.y) / len, z: (to.z - from.z) / len };
  U.sound(d, 'mob.enderdragon.growl', from, 0.6, 1.4);
  const hit = new Set();
  let pos = U.add(from, v);
  for (let i = 0; i < n; i++) {
    U.fxn(d, B.p[0], pos, 0.25, 0.25, 0.25, 4);
    if (B.p[1]) U.fx(d, B.p[1], pos);
    if (B.col) for (let k = 0; k < 3; k++) U.dust(d, { x: pos.x + Math.random() * 0.5 - 0.25, y: pos.y + Math.random() * 0.5 - 0.25, z: pos.z + Math.random() * 0.5 - 0.25 }, ...B.col);
    for (const q of U.targets(d, pos, 1.7)) {
      if (hit.has(q.id)) continue;
      hit.add(q.id);
      U.hurt(q, B.dmg, src, B.cause ?? EntityDamageCause.fire);
      B.on(q);
    }
    if (!U.passable(d, pos)) { U.fx(d, 'minecraft:large_explosion', pos); break; }
    pos = U.add(pos, U.mul(v, 0.8));
  }
  return true;
}

// ---------------------------------------------------------------- オーラ（10tickごと）
const AURA = {
  ghost: (d, c) => U.fx(d, 'minecraft:soul_particle', U.add(c, U.v3(0, 0.4, 0))),
  thunder: (d, c) => U.fxn(d, 'minecraft:electric_spark_particle', U.add(c, U.v3(0, 1, 0)), 0.4, 0.6, 0.4, 3),
  mage: (d, c) => U.fxn(d, 'minecraft:evoker_spell', U.add(c, U.v3(0, 1.2, 0)), 0.4, 0.6, 0.4, 2),
  darkwitch: (d, c) => U.fxn(d, 'minecraft:evoker_spell', U.add(c, U.v3(0, 1.2, 0)), 0.4, 0.6, 0.4, 2),
  warden_g: (d, c) => U.fx(d, 'minecraft:glow_particle', U.add(c, U.v3(0, 1.2, 0))),
  archer: (d, c) => U.fx(d, 'minecraft:snowflake_particle', U.add(c, U.v3(0, 1, 0))),
  icesoldier: (d, c) => U.fx(d, 'minecraft:snowflake_particle', U.add(c, U.v3(0, 1, 0))),
  firespirit: (d, c) => U.fxn(d, 'minecraft:basic_flame_particle', U.add(c, U.v3(0, 1, 0)), 0.4, 0.6, 0.4, 3),
  windspirit: (d, c) => U.fxn(d, 'minecraft:white_smoke_particle', U.add(c, U.v3(0, 0.5, 0)), 0.4, 0.3, 0.4, 2),
  scorpion: (d, c) => U.dust(d, U.add(c, U.v3(Math.random() - 0.5, 0.4, Math.random() - 0.5)), 0.9, 0.7, 0.1),
  goldslime: (d, c) => U.fxn(d, 'minecraft:wax_particle', U.add(c, U.v3(0, 0.5, 0)), 0.3, 0.3, 0.3, 2),
  e_fire: (d, c) => { U.fxn(d, 'minecraft:basic_flame_particle', U.add(c, U.v3(0, 1, 0)), 0.35, 0.6, 0.35, 4); U.fx(d, 'minecraft:lava_particle', U.add(c, U.v3(0, 1, 0))); },
  e_ice: (d, c) => { U.fxn(d, 'minecraft:snowflake_particle', U.add(c, U.v3(0, 1, 0)), 0.35, 0.6, 0.35, 4); U.fx(d, 'minecraft:endrod', U.add(c, U.v3(0, 1.5, 0))); },
  e_poison: (d, c) => { for (let i = 0; i < 4; i++) U.dust(d, U.add(c, U.v3(Math.random() * 1.2 - 0.6, 0.6, Math.random() * 1.2 - 0.6)), 0.3, 0.9, 0.2); },
  wyvern: (d, c) => { U.fxn(d, 'minecraft:basic_flame_particle', c, 1.2, 0.4, 1.2, 6); U.fx(d, 'minecraft:basic_smoke_particle', c); },
};
const ELITE_BREATH = { e_fire: 'fire', e_ice: 'ice', e_poison: 'poison' };
const timer = new Map();

export function mobTick() {
  const seen = new Set();
  const dim = U.OW();
  for (const d of [dim, world.getDimension('nether'), world.getDimension('the_end')]) {
    for (const p of d.getPlayers()) {
      let list = [];
      try { list = d.getEntities({ location: p.location, maxDistance: 96, families: ['tsumiki'] }); } catch { }
      for (const e of list) {
        if (seen.has(e.id)) continue;
        seen.add(e.id);
        try { tickOne(e); } catch (err) { console.warn(`[つみき] ${err}`); }
      }
    }
  }
  for (const id of timer.keys()) if (!seen.has(id)) timer.delete(id);
}

function tickOne(e) {
  const k = e.typeId.slice(8);
  if (isBoss(k)) return bossTick(e, k);
  const d = e.dimension, c = e.location;
  const near = d.getPlayers({ location: c, maxDistance: k === 'wyvern' ? 96 : 40 }).length > 0;
  if (near) AURA[k]?.(d, c);
  const t = (timer.get(e.id) ?? 0) + 1;
  timer.set(e.id, t);
  if (ELITE_BREATH[k] && t >= 8 && breath(e, ELITE_BREATH[k], 12, 9)) timer.set(e.id, 0);
  if (k === 'wyvern' && t >= 8 && breath(e, 'fire', 28, 22)) timer.set(e.id, 0);
}

// ---------------------------------------------------------------- 夜空の ひりゅう（1分ごと）
export function wyvernCheck() {
  const time = world.getTimeOfDay();
  if (time < 13000 || time > 23000) return;
  const d = U.OW();
  for (const p of d.getPlayers()) {
    const top = d.getTopmostBlock({ x: p.location.x, z: p.location.z });
    if (top && top.location.y > p.location.y + 1) continue;  // 屋根の 下
    if (d.getEntities({ type: 'tsumiki:wyvern', location: p.location, maxDistance: 96 }).length) continue;
    if (Math.random() > 0.35) continue;
    const off = U.pick([[28, 0], [-28, 0], [0, 28], [0, -28]]);
    const at = { x: p.location.x + off[0], y: p.location.y + 22, z: p.location.z + off[1] };
    spawnMon('wyvern', d, at, false);
    U.fxn(d, 'minecraft:basic_flame_particle', at, 2, 1, 2, 60);
    U.sound(d, 'mob.enderdragon.growl', at, 2, 1.3);
    U.msgNear(d, at, 96, '§c§l夜空に 炎を まとった ひりゅうが あらわれた！');
  }
}

// ---------------------------------------------------------------- たおしたとき
const KILL_EXP = {
  zombie: 6, husk: 7, drowned: 7, zombie_villager_v2: 6, skeleton: 7, stray: 8, bogged: 8, spider: 6, cave_spider: 6, creeper: 9,
  slime: 2, magma_cube: 3, silverfish: 2, endermite: 2, enderman: 15, witch: 14, pillager: 10, vindicator: 18, evocation_illager: 40,
  ravager: 40, vex: 6, phantom: 8, blaze: 15, ghast: 20, wither_skeleton: 18, piglin_brute: 20, hoglin: 12, zoglin: 12, guardian: 12,
  elder_guardian: 120, shulker: 15, breeze: 25, creaking: 20, warden: 200, piglin: 8, wither: 400, ender_dragon: 800, parched: 8, camel_husk: 10,
};

export function onKill(dead, killer) {
  if (!killer || killer.typeId !== 'minecraft:player') return;
  const t = dead.typeId;
  U.addv(killer, 'kills', 1);
  if (t.startsWith('minecraft:')) { gain(killer, KILL_EXP[t.slice(10)] ?? 0); return; }
  if (!t.startsWith('tsumiki:')) return;
  const k = t.slice(8);
  if (k === 'npc' || isBoss(k)) return;
  const base = KILL_EXP[DATA.mobs[k]?.base] ?? 6;
  if (k === 'goldslime') {
    gain(killer, base + 120);
    U.giveId(killer, 'minecraft:gold_ingot', 3);
    U.msg(killer, '§6きんいろぷるキューブを たおした！ けいけんちが たくさん 入った！');
    U.psound(killer, 'note.bell', 1, 1.5);
  } else if (k.startsWith('e_') || k === 'wyvern') {
    gain(killer, base + 50);
    U.giveId(killer, 'minecraft:emerald', 2);
    U.msg(killer, '§6強敵を たおした！ けいけんち +50 と エメラルドを 手に入れた！');
    U.psound(killer, 'random.toast', 0.5, 1.6);
  } else {
    gain(killer, base + 25);
    if (Math.random() < 1 / 3) U.giveId(killer, 'minecraft:emerald', 1);
  }
}
