// 魔物：ふつうの 敵が 変身する・光る強敵・ひりゅう・オーラ・たおしたときの けいけんち
import { world, system, EntityDamageCause, Difficulty } from '@minecraft/server';
import { DATA } from './data.js';
import * as U from './util.js';
import { gain } from './player.js';
import { bossTick, isBoss } from './bosses.js';
import { inTown, nearSite } from './world.js';
import { fantasyAt, fantasyReplace, FANTASY } from './fantasy.js';
import { questKill } from './quests.js';

// ---------------------------------------------------------------- 名前と 装備
const LOOK = {
  goblin: ['§a§lゴブリン', { mainhand: 'stone_sword' }],
  ghost: ['§7§lさまよう亡霊', { mainhand: 'iron_sword' }],
  knight: ['§f§l骨の騎士', { mainhand: 'iron_sword', offhand: 'shield', head: 'iron_helmet', chest: 'iron_chestplate' }],
  mimic: ['§6§lミミック', {}],
  mage: ['§5§l闇の魔導士', {}],
  stoneguard: ['§7§l岩の番兵', {}],
  warden_g: ['§b§l古代の守り手', { head: 'golden_helmet', chest: 'golden_chestplate', mainhand: 'golden_sword' }],
  archer: ['§b§l古代の弓兵', { head: 'golden_helmet', mainhand: 'bow' }],
  thunder: ['§e§l雷ボム', {}],
  orc: ['§2§lオークの戦士', { mainhand: 'iron_axe' }],
  scorpion: ['§6§l毒サソリ', {}],
  firespirit: ['§c§l炎の精霊', {}],
  windspirit: ['§f§l風の精霊', {}],
  darkwitch: ['§5§l暗闇の魔女', {}],
  bigslime: ['§a§lジャイアントスライム', {}],
  icesoldier: ['§b§l氷の兵', { head: 'diamond_helmet', mainhand: 'bow' }],
  snowman: ['§f§l雪だるま兵', { mainhand: 'snowball' }],
  mummy: ['§e§lミイラ', { head: 'leather_helmet', chest: 'leather_chestplate' }],
  skrider: ['§f§l骨の騎兵', { mainhand: 'bow', head: 'iron_helmet', chest: 'iron_chestplate' }],
  e_fire: ['§6§l炎の騎士', { head: 'golden_helmet', chest: 'golden_chestplate', mainhand: 'golden_sword' }],
  e_ice: ['§b§l氷の射手', { head: 'diamond_helmet', mainhand: 'bow' }],
  e_poison: ['§2§l毒蜘蛛の女王', {}],
  wyvern: ['§c§l飛竜', {}],
  goldslime: ['§6§l金色ぷるキューブ', {}],
  // 幻想の森
  pixie: ['§d§lいたずら妖精', { mainhand: 'golden_sword' }],
  shroom: ['§c§l踊りキノコ', {}],
  treant: ['§2§l迷いの大樹', {}],
  shadowbeast: ['§5§l影の獣', {}],
  wisp: ['§d§l迷い火の鬼火', {}],
  darkknight: ['§5§l闇の森の騎士', { mainhand: 'netherite_sword', head: 'netherite_helmet', chest: 'netherite_chestplate' }],
  silverbug: ['§f§l銀色の甲虫', {}],
  icefairy: ['§b§l氷の妖精', { mainhand: 'diamond_sword' }],
  silverknight: ['§f§l白銀の騎士', { mainhand: 'iron_sword', offhand: 'shield', head: 'iron_helmet', chest: 'iron_chestplate' }],
  toxslime: ['§a§l毒沼スライム', {}],
  bogman: ['§2§l沼の亡者', { mainhand: 'trident' }],
  bogwitch: ['§a§l毒沼の魔女', {}],
};
/** 強敵（たおすと ごほうびが 多い） */
const STRONG = ['treant', 'darkknight', 'silverknight', 'bogwitch'];

export function spawnMon(k, dim, loc, fx = true) {
  let e;
  try { e = dim.spawnEntity(`tsumiki:${k}`, loc); } catch { return undefined; }
  const [name, gear] = LOOK[k] ?? [DATA.mobs[k]?.name ?? k, {}];
  // 頭の 上に 名前は 出さない（名前は 倒したときの お知らせに だけ 使う）
  U.equipMob(e, gear);
  if (k === 'goldslime') U.effect(e, 'speed', 99999, 2);
  if (k === 'skrider') {
    try {
      const h = dim.spawnEntity('minecraft:skeleton_horse', loc);
      h.getComponent('minecraft:rideable')?.addRider(e);
    } catch { }
  }
  if (k.startsWith('e_') || STRONG.includes(k)) U.fxn(dim, 'minecraft:totem_particle', U.add(loc, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 20);
  if (fx) U.fxn(dim, 'minecraft:basic_portal_particle', U.add(loc, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 30);
  return e;
}

// ---------------------------------------------------------------- ふつうの 敵が 出たとき（ジャバ版と おなじ 確率）
const ZOMB = ['minecraft:zombie', 'minecraft:husk', 'minecraft:drowned', 'minecraft:zombie_villager_v2'];
const SKEL = ['minecraft:skeleton', 'minecraft:stray', 'minecraft:bogged'];
const SPID = ['minecraft:spider', 'minecraft:cave_spider'];
// 外の 世界の ふつうの 魔物は 全て この アドオンの 魔物に 置きかえる（[から, まで, 魔物]：1〜100 の くじ）
const CONVERT = {
  'minecraft:zombie': [[1, 40, 'goblin'], [41, 65, 'orc'], [66, 85, 'ghost'], [86, 100, 'darkwitch']],
  'minecraft:zombie_villager_v2': [[1, 60, 'goblin'], [61, 100, 'orc']],
  'minecraft:husk': [[1, 60, 'mummy'], [61, 85, 'scorpion'], [86, 100, 'goblin']],
  'minecraft:drowned': [[1, 100, 'bogman']],
  'minecraft:skeleton': [[1, 55, 'knight'], [56, 75, 'skrider'], [76, 100, 'archer']],
  'minecraft:stray': [[1, 65, 'icesoldier'], [66, 100, 'snowman']],
  'minecraft:bogged': [[1, 60, 'bogman'], [61, 100, 'knight']],
  'minecraft:creeper': [[1, 60, 'thunder'], [61, 80, 'firespirit'], [81, 100, 'windspirit']],
  'minecraft:spider': [[1, 75, 'scorpion'], [76, 100, 'shadowbeast']],
  'minecraft:cave_spider': [[1, 100, 'scorpion']],
  'minecraft:slime': [[1, 100, 'bigslime']],
  'minecraft:witch': [[1, 100, 'darkwitch']],
  'minecraft:phantom': [[1, 100, 'wisp']],
  'minecraft:silverfish': [[1, 100, 'silverbug']],
};

// スライムの 魔物は 倒れると ふつうの スライムに 分かれようと するので、その 小さな スライムは 消す
const slimeDeaths = [];
/** 倒れた とき（main.js から） */
export function noteDeath(e) {
  try {
    if (!/^tsumiki:(bigslime|toxslime|goldslime)$/.test(e.typeId)) return;
    slimeDeaths.push({ dim: e.dimension.id, loc: { ...e.location }, tick: system.currentTick });
    while (slimeDeaths.length > 20) slimeDeaths.shift();
  } catch { }
}
export function onSpawn(e) {
  const t = e.typeId;
  if (!t.startsWith('minecraft:')) return;
  if (t === 'minecraft:slime' && slimeDeaths.some((d) => d.dim === e.dimension.id && system.currentTick - d.tick < 60 && U.dist(d.loc, e.location) < 5)) { e.remove(); return; }
  let fam = false;
  try { fam = e.matches({ families: ['monster'] }); } catch { }
  if (!fam) return;
  if (inTown(e.location)) { e.remove(); return; }  // 町の 中には 魔物は 出ない
  if (e.dimension.id !== 'minecraft:overworld') return;
  if (!CONVERT[t]) return;  // ネザー・エンドの 敵、襲撃の 敵、海の神殿の 番人などは そのまま
  let k;
  if (t === 'minecraft:slime' && Math.random() < 0.06) k = 'goldslime';
  else {
    const r = U.rand(1, 100);
    if (Math.random() < 0.07) k = ZOMB.includes(t) ? 'e_fire' : SKEL.includes(t) ? 'e_ice' : SPID.includes(t) ? 'e_poison' : undefined;
    k ??= CONVERT[t].find(([a, b]) => r >= a && r <= b)?.[2];
  }
  const fk = fantasyAt(e.dimension, e.location);  // 幻想の バイオームでは その森の 魔物に なりやすい
  if (fk && !k?.startsWith('e_') && k !== 'goldslime') k = fantasyReplace(fk) ?? k;
  if (!k) return;
  const loc = e.location, dim = e.dimension;
  e.remove();
  spawnMon(k, dim, loc, false);
}

// ---------------------------------------------------------------- 昼も 夜も 魔物が 出る（夜は もっと 多い）
// ふつうの 魔物は 昼に 出ないので、プレイヤーの まわりに こちらで 呼ぶ。この 魔物たちは 日の光で 燃えない
const WILD_DAY = ['goblin', 'goblin', 'orc', 'knight', 'ghost', 'thunder', 'bigslime', 'skrider'];
const WILD_NIGHT = ['goblin', 'orc', 'knight', 'knight', 'ghost', 'thunder', 'skrider', 'darkwitch', 'firespirit', 'windspirit', 'mage'];
const WILD_STRONG = ['e_fire', 'e_ice', 'e_poison'];
/** @type {[RegExp, string[]][]} */
const WILD_BIOME = [[/desert|mesa|badlands/, ['mummy', 'scorpion', 'goblin']], [/ice|frozen|snow|cold|grove|jagged|frozen_peaks/, ['icesoldier', 'snowman', 'knight']]];
export const isNight = () => { const t = world.getTimeOfDay(); return t >= 12800 && t <= 23200; };
/** 5秒ごと */
export function wildSpawnTick() {
  try { if (world.getDifficulty() === Difficulty.Peaceful) return; } catch { }
  const d = U.OW(), night = isNight();
  for (const p of U.targets(d, { x: 0, y: 0, z: 0 }, 1e9)) {
    if (inTown(p.location) || p.location.y < 40) continue;
    if (!night && Math.random() > 0.6) continue;
    let near = 0;
    try { near = d.getEntities({ location: p.location, maxDistance: 40, families: ['tk_mon'] }).length; } catch { }
    const cap = night ? 12 : 5;
    let n = Math.min(cap - near, night ? U.rand(2, 3) : 1);
    for (let i = 0; i < n * 3 && n > 0; i++) {  // 置けない 場所なら 別の 場所を ためす
      const a = Math.random() * Math.PI * 2, r = 16 + Math.random() * 12;
      const x = Math.floor(p.location.x + Math.cos(a) * r), z = Math.floor(p.location.z + Math.sin(a) * r);
      try { if (!d.isChunkLoaded({ x, y: 64, z })) continue; } catch { continue; }
      const gy = U.ground(d, x, z);
      if (gy === undefined || Math.abs(gy - p.location.y) > 10) continue;
      const at = { x: x + 0.5, y: gy + 1, z: z + 0.5 };
      if (!U.passable(d, at) || d.getBlock({ x, y: gy, z })?.isLiquid || inTown(at) || nearSite(x, z, 4)) continue;
      let k;
      const fk = fantasyAt(d, at);
      if (Math.random() < (night ? 0.06 : 0.03)) k = U.pick(WILD_STRONG);
      else if (fk) k = Math.random() < 0.1 ? FANTASY[fk].strong : U.pick(FANTASY[fk].mobs);
      else {
        let id = '';
        try { id = d.getBiome(at).id; } catch { }
        const b = WILD_BIOME.find(([re]) => re.test(id));
        k = b && Math.random() < 0.7 ? U.pick(b[1]) : U.pick(night ? WILD_NIGHT : WILD_DAY);
      }
      spawnMon(k, d, at, true);
      n--;
    }
  }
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
  // 幻想の森
  pixie: (d, c) => { U.dust(d, U.add(c, U.v3(0, 0.5, 0)), 1, 0.5, 0.9); U.dust(d, U.add(c, U.v3(0.3, 0.8, -0.3)), 1, 0.9, 1); },
  shroom: (d, c) => U.dust(d, U.add(c, U.v3(Math.random() - 0.5, 1, Math.random() - 0.5)), 1, 0.3, 0.3),
  treant: (d, c) => U.dust(d, U.add(c, U.v3(Math.random() * 2 - 1, 3.5, Math.random() * 2 - 1)), 0.3, 0.8, 0.2),
  shadowbeast: (d, c) => U.fxn(d, 'minecraft:basic_smoke_particle', U.add(c, U.v3(0, 0.6, 0)), 0.4, 0.3, 0.4, 3),
  wisp: (d, c) => { U.dust(d, U.add(c, U.v3(0, 0.6, 0)), 0.65, 0.2, 1); U.fx(d, 'minecraft:soul_particle', U.add(c, U.v3(0, 0.4, 0))); },
  darkknight: (d, c) => { U.fxn(d, 'minecraft:soul_particle', U.add(c, U.v3(0, 1.2, 0)), 0.4, 0.8, 0.4, 2); U.dust(d, U.add(c, U.v3(0, 2.2, 0)), 0.5, 0.1, 0.8); },
  silverbug: (d, c) => U.fx(d, 'minecraft:endrod', U.add(c, U.v3(0, 0.5, 0))),
  icefairy: (d, c) => { U.fx(d, 'minecraft:snowflake_particle', U.add(c, U.v3(0, 0.5, 0))); U.dust(d, U.add(c, U.v3(0, 0.7, 0)), 0.6, 0.95, 1); },
  silverknight: (d, c) => { U.fxn(d, 'minecraft:snowflake_particle', U.add(c, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 3); U.fx(d, 'minecraft:endrod', U.add(c, U.v3(0, 2.4, 0))); },
  toxslime: (d, c) => U.dust(d, U.add(c, U.v3(Math.random() - 0.5, 0.6, Math.random() - 0.5)), 0.6, 1, 0.2),
  bogman: (d, c) => U.dust(d, U.add(c, U.v3(0, 0.3, 0)), 0.35, 0.6, 0.15),
  bogwitch: (d, c) => { U.fxn(d, 'minecraft:evoker_spell', U.add(c, U.v3(0, 1.5, 0)), 0.4, 0.6, 0.4, 2); U.dust(d, U.add(c, U.v3(0, 2.4, 0)), 0.4, 1, 0.2); },
};
// 幻想の森の 魔物の わざ（10tickごとに 数を ふやし、t に なったら つかう）
const SKILL = {
  darkknight: { t: 8, f: (e) => breath(e, 'soul', 12, 9) },
  silverknight: { t: 8, f: (e) => breath(e, 'ice', 12, 9) },
  bogwitch: { t: 8, f: (e) => breath(e, 'poison', 14, 10) },
  icefairy: { t: 10, f: (e) => breath(e, 'ice', 7, 6) },
  treant: {  // 根っこ：足もとから 根が つき出る
    t: 8, f: (e) => {
      const tg = U.targets(e.dimension, e.location, 8)[0];
      if (!tg) return false;
      const d = e.dimension, at = tg.location;
      U.sound(d, 'dig.grass', at, 1, 0.6);
      for (let i = 0; i < 10; i++) U.dust(d, U.add(at, U.v3(Math.random() * 1.6 - 0.8, Math.random() * 1.5, Math.random() * 1.6 - 0.8)), 0.45, 0.3, 0.1);
      for (const q of U.targets(d, at, 1.8)) { U.hurt(q, 5, e); U.effect(q, 'slowness', 3, 2, true); }
      U.msg(tg, '§2足元から木の根が突き出た！');
      return true;
    },
  },
  shroom: {  // ほうし：近くに いると どく と めまい
    t: 6, f: (e) => {
      const d = e.dimension, list = U.targets(d, e.location, 3.5);
      if (!list.length) return false;
      for (let i = 0; i < 14; i++) U.dust(d, U.add(e.location, U.v3(Math.random() * 3 - 1.5, Math.random() * 1.6, Math.random() * 3 - 1.5)), 1, 0.85, 0.3);
      for (const q of list) { U.effect(q, 'poison', 3, 0, true); U.effect(q, 'nausea', 5, 0, true); }
      return true;
    },
  },
  toxslime: {  // どくの からだ：ふれると どく
    t: 2, f: (e) => {
      const list = U.targets(e.dimension, e.location, 1.8);
      for (const q of list) U.effect(q, 'poison', 2, 0, true);
      return list.length > 0;
    },
  },
  pixie: {  // いたずら：ふわっと うかされる
    t: 12, f: (e) => {
      const tg = U.targets(e.dimension, e.location, 6)[0];
      if (!tg) return false;
      U.effect(tg, 'levitation', 1, 1, true);
      U.fxn(e.dimension, 'minecraft:villager_happy', tg.location, 0.4, 0.5, 0.4, 8);
      U.msg(tg, '§d妖精のいたずらで体が浮き上がった！');
      return true;
    },
  },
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
  const S = SKILL[k];
  if (S && near && t >= S.t && S.f(e)) timer.set(e.id, 0);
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
    U.msgNear(d, at, 96, '§c§l夜空に炎をまとった飛竜が現れた！');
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
  let mon = false;
  try { mon = dead.matches({ families: ['monster'] }); } catch { }
  if (t.startsWith('tsumiki:') || KILL_EXP[t.slice(10)] !== undefined) mon = true;  // たおれた あとは 調べられない ことが あるので 表でも
  if (mon) U.addv(killer, 'kills', 1);
  if (t.startsWith('minecraft:')) {
    if (mon) questKill(killer, undefined);
    gain(killer, KILL_EXP[t.slice(10)] ?? 0);
    return;
  }
  if (!t.startsWith('tsumiki:')) return;
  const k = t.slice(8);
  if (k === 'npc' || isBoss(k)) return;
  questKill(killer, k);
  const base = KILL_EXP[DATA.mobs[k]?.base] ?? 6;
  if (k === 'goldslime') {
    gain(killer, base + 120);
    U.giveId(killer, 'minecraft:gold_ingot', 3);
    U.bar(killer, '§6金色ぷるキューブを倒した！経験値たくさん！', 60);
    U.psound(killer, 'note.bell', 1, 1.5);
  } else if (k.startsWith('e_') || k === 'wyvern' || STRONG.includes(k)) {
    gain(killer, base + 50);
    U.giveId(killer, 'minecraft:emerald', 2);
    U.bar(killer, '§6強敵を倒した！経験値 +50・エメラルド 2個', 60);
    U.psound(killer, 'random.toast', 0.5, 1.6);
  } else {
    gain(killer, base + 25);
    if (Math.random() < 1 / 3) U.giveId(killer, 'minecraft:emerald', 1);
  }
}
