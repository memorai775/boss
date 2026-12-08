// 世界：町や ダンジョンを 置く・地図・しかけブロック・町の人と お店・乗り物
import { world, system, ItemStack, BlockVolume } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import { DATA } from './data.js';
import * as U from './util.js';
import { gain, jobMenu, statusText, mpMax } from './player.js';
import { spawnNpc, herb, elderTalk, placeElderAt } from './quests.js';
import { spawnMon } from './mobs.js';
import { summonBoss } from './bosses.js';

// ================================================================= 場所の 種類
const LAND = ['plains', 'sunflower_plains', 'meadow', 'forest', 'forest_hills', 'birch_forest', 'birch_forest_hills', 'flower_forest', 'roofed_forest',
  'taiga', 'taiga_hills', 'ice_plains', 'savanna', 'savanna_plateau', 'desert', 'desert_hills', 'cherry_grove', 'birch_forest_mutated', 'mega_taiga',
  'redwood_taiga_mutated', 'cold_taiga', 'jungle', 'jungle_edge', 'mesa', 'mesa_plateau_stone', 'extreme_hills', 'extreme_hills_plus_trees', 'grove', 'swampland'];
const FLAT = ['plains', 'sunflower_plains', 'meadow', 'forest', 'birch_forest', 'flower_forest', 'taiga', 'ice_plains', 'savanna', 'cherry_grove', 'desert'];
export const KINDS = {
  capital: { dy: 0, surface: true, biomes: [], title: '§6§lはじまりの王都 アルテア', sub: 'みんなが 帰る 町。お店も 宿屋も ある' },
  town: { cell: 640, dy: 0, surface: true, biomes: FLAT, title: '§a§l交易の町 ベルン', sub: 'お店・宿屋・地図屋が ある 安全な 町', flag: 'town' },
  dungeon: { cell: 416, dy: -14, surface: false, biomes: LAND, title: '§c§lまものの巣', sub: '奥には 巣の主が ひそんでいる……' },
  ancient: { cell: 896, dy: 0, surface: true, biomes: ['desert', 'savanna', 'plains', 'mesa', 'ice_plains', 'meadow', 'jungle_edge'], title: '§b§l古代都市 ルミナス', sub: 'ねむれる 王の 都' },
  treasure: { cell: 288, dy: -2, surface: false, biomes: [...LAND, 'beach', 'cold_beach', 'stone_beach'] },
  icecastle: { cell: 640, dy: 0, surface: true, biomes: ['ice_plains', 'cold_taiga', 'ice_plains_spikes', 'snowy_slopes', 'grove', 'frozen_peaks'], title: '§b§lこおりの城', sub: '女王セリシアの 住む 永遠の 冬' },
  pyramid: { cell: 640, dy: 0, surface: true, biomes: ['desert', 'desert_hills', 'mesa', 'mesa_bryce'], title: '§6§l砂漠の 大ピラミッド', sub: 'ファラオが ねむる 王墓' },
  tower: { cell: 704, dy: 0, surface: true, biomes: ['plains', 'meadow', 'extreme_hills', 'savanna', 'cherry_grove', 'forest', 'sunflower_plains', 'birch_forest'], title: '§f§lてんくうの塔', sub: '9階の 屋上に かぜの王が いる' },
};
for (const K of Object.values(KINDS)) K.biomes = K.biomes.map((b) => `minecraft:${b}`);
const size = (k) => DATA.sizes[k];

// ================================================================= 場所の 記録
let sites;
function load() {
  if (!sites) sites = JSON.parse(U.wget('sites', '[]'));
  return sites;
}
function save() { U.wset('sites', JSON.stringify(sites)); }
function salt() {
  let s = U.wget('salt');
  if (s === undefined) { s = Math.floor(Math.random() * 1e9); U.wset('salt', s); }
  return s;
}
function hash(a, b, c) {
  let h = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791) ^ salt();
  h = Math.imul(h ^ (h >>> 13), 0x5bd1e995);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
}
const KSALT = { town: 1, dungeon: 2, ancient: 3, treasure: 4, icecastle: 5, pyramid: 6, tower: 7 };
function candidate(k, cx, cz) {
  const c = KINDS[k].cell, m = c * 0.65;
  return { x: Math.floor(cx * c + (c - m) / 2 + hash(cx, cz, KSALT[k]) * m), z: Math.floor(cz * c + (c - m) / 2 + hash(cz, cx, KSALT[k] + 9) * m) };
}
function overlaps(k, x, z) {
  const [sx, , sz] = size(k);
  return load().some((s) => {
    const [ox, , oz] = size(s.k);
    return Math.abs(s.x - x) < (sx + ox) / 2 + 12 && Math.abs(s.z - z) < (sz + oz) / 2 + 12;
  });
}
function nearElder(x, z) {
  const e = U.wget('elderPos');
  if (!e) return false;
  const p = JSON.parse(e);
  return Math.hypot(p.x - x, p.z - z) < 64;
}
function addSite(k, x, z, forced = false) {
  const s = { k, x, z, st: 'plan', forced };
  load().push(s);
  save();
  return s;
}

// ---------------------------------------------------------------- 近くを 歩いたら 場所を きめる（ジャバ版の 自然生成の かわり）
// はじまりの王都：さいしょに 来た プレイヤーの 場所に 1つだけ 作る（復活地点に なる）
function capitalCheck(d) {
  if (load().some((s) => s.k === 'capital')) return;
  const p = d.getPlayers()[0];
  if (!p) return;
  const x = Math.floor(p.location.x), z = Math.floor(p.location.z);
  addSite('capital', x, z, true);
  const [sx, , sz] = size('capital');
  try { d.runCommand(`tickingarea add ${x - sx / 2 - 2 | 0} 0 ${z - sz / 2 - 2 | 0} ${x + sx / 2 + 2 | 0} 0 ${z + sz / 2 + 2 | 0} tk_capital true`); } catch { }
  U.msg(p, '§6はじまりの王都を 建てています……少し まってね。');
}

export function discover() {
  const d = U.OW();
  capitalCheck(d);
  for (const p of d.getPlayers()) {
    const l = p.location;
    for (const k of Object.keys(KINDS)) {
      const c = KINDS[k].cell;
      if (!c) continue;
      const cx0 = Math.floor(l.x / c), cz0 = Math.floor(l.z / c);
      for (let cx = cx0 - 1; cx <= cx0 + 1; cx++) for (let cz = cz0 - 1; cz <= cz0 + 1; cz++) {
        const key = `c:${k}:${cx}:${cz}`;
        if (U.wget(key) !== undefined) continue;
        const cand = candidate(k, cx, cz);
        if (Math.hypot(cand.x - l.x, cand.z - l.z) > 96) continue;
        const probe = { x: cand.x, y: Math.max(-60, Math.min(300, Math.floor(l.y))), z: cand.z };
        if (!d.isChunkLoaded(probe)) continue;
        const top = d.getTopmostBlock({ x: cand.x, z: cand.z });
        if (!top) continue;
        let biome;
        try { biome = d.getBiome({ x: cand.x, y: top.location.y, z: cand.z }).id; } catch { continue; }
        U.wset(key, 1);
        if (KINDS[k].biomes.includes(biome) && !overlaps(k, cand.x, cand.z) && !nearElder(cand.x, cand.z)) addSite(k, cand.x, cand.z);
      }
    }
  }
  for (const s of load()) if (s.st === 'plan') tryPlace(s);
}

const TREES = ['oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak'].flatMap((w) => [`minecraft:${w}_leaves`, `minecraft:${w}_log`])
  .concat(['minecraft:azalea_leaves', 'minecraft:azalea_leaves_flowered', 'minecraft:mangrove_roots', 'minecraft:vine', 'minecraft:snow_layer', 'minecraft:bee_nest']);
const FILLABLE = ['minecraft:air', 'minecraft:water', 'minecraft:flowing_water', 'minecraft:lava', 'minecraft:flowing_lava', 'minecraft:short_grass', 'minecraft:tall_grass'];

function tryPlace(s) {
  const d = U.OW();
  const [sx, sy, sz] = size(s.k);
  if (!d.getPlayers().some((p) => Math.hypot(p.location.x - s.x, p.location.z - s.z) < 80)) return;
  const x0 = s.x - Math.floor(sx / 2), z0 = s.z - Math.floor(sz / 2);
  const pts = [[s.x, s.z], [x0 + 1, z0 + 1], [x0 + sx - 2, z0 + 1], [x0 + 1, z0 + sz - 2], [x0 + sx - 2, z0 + sz - 2]];
  for (const [x, z] of pts) if (!d.isChunkLoaded({ x, y: 64, z })) return;
  const ys = pts.map(([x, z]) => U.ground(d, x, z)).filter((y) => y !== undefined).sort((a, b) => a - b);
  if (ys.length < 3) return;
  const gy = ys[Math.floor(ys.length / 2)];
  const K = KINDS[s.k];
  const o = { x: x0, y: gy + K.dy, z: z0 };
  try {
    if (K.surface) {
      for (let y = o.y + 1; y < o.y + sy + 16; y++) d.fillBlocks(new BlockVolume({ x: x0, y, z: z0 }, { x: x0 + sx - 1, y, z: z0 + sz - 1 }), 'minecraft:air', { blockFilter: { includeTypes: TREES } });
      for (let y = o.y - 8; y < o.y; y++) d.fillBlocks(new BlockVolume({ x: x0, y, z: z0 }, { x: x0 + sx - 1, y, z: z0 + sz - 1 }), 'minecraft:dirt', { blockFilter: { includeTypes: FILLABLE } });
    }
    if (s.k === 'capital') {  // 上に 残った 山の 出っぱりも けずる
      for (let y = o.y + sy; y < o.y + sy + 24; y++) d.fillBlocks(new BlockVolume({ x: x0, y, z: z0 }, { x: x0 + sx - 1, y, z: z0 + sz - 1 }), 'minecraft:air');
    }
    if (s.k === 'capital') for (const [nm, tx, tz] of /** @type {any[]} */ (DATA.capital.tiles)) world.structureManager.place(`tsumiki:${nm}`, d, { x: o.x + tx, y: o.y, z: o.z + tz });
    else world.structureManager.place(`tsumiki:${s.k}`, d, o);
  } catch (e) { console.warn(`[つみき] ${s.k} を 置けなかった: ${e}`); return; }
  s.st = 'done';
  s.o = [o.x, o.y, o.z];
  save();
  if (s.k === 'capital') capitalDone(d, o);
}

function capitalDone(d, o) {
  const [sx, , sz] = size('capital');
  const [ax, ay, az] = DATA.capital.spawn;
  const sp = { x: o.x + ax, y: o.y + ay, z: o.z + az };
  try { world.setDefaultSpawnLocation(sp); } catch (e) { console.warn(`[つみき] 復活地点: ${e}`); }
  try { d.runCommand('gamerule spawnradius 0'); } catch { }
  try { d.runCommand('tickingarea remove tk_capital'); } catch { }
  for (const p of d.getPlayers()) {  // 町の 中や 近くに いる 人は 広場へ
    const l = p.location;
    if (l.x > o.x - 8 && l.x < o.x + sx + 8 && l.z > o.z - 8 && l.z < o.z + sz + 8) p.teleport({ x: sp.x + 0.5, y: sp.y, z: sp.z + 0.5 });
  }
  world.sendMessage('§6§lはじまりの王都 アルテア が できた！ §r§fここが みんなの 復活地点です。広場の 村長ポルカに 話しかけよう。');
}
export function capitalSpawn() {
  const s = load().find((q) => q.k === 'capital' && q.st === 'done');
  if (!s) return undefined;
  const [ax, ay, az] = DATA.capital.spawn;
  return { x: s.o[0] + ax + 0.5, y: s.o[1] + ay, z: s.o[2] + az + 0.5 };
}

function inside(s, l, pad = 0) {
  if (s.st !== 'done') return false;
  const [sx, sy, sz] = size(s.k), [ox, oy, oz] = s.o;
  return l.x >= ox - pad && l.x < ox + sx + pad && l.z >= oz - pad && l.z < oz + sz + pad && l.y >= oy - 8 && l.y < oy + sy + 12;
}
/** 町・ダンジョンなどの 予定地や 村長の 村の 近くか */
export function nearSite(x, z, pad = 8) {
  return nearElder(x, z) || load().some((s) => {
    const [sx, , sz] = size(s.k);
    return Math.abs(s.x - x) < sx / 2 + pad && Math.abs(s.z - z) < sz / 2 + pad;
  });
}
export function inTown(l) { return load().some((s) => (s.k === 'town' || s.k === 'capital') && inside(s, l, 6)); }

// 入ったときの あいさつ（1人 1回）
export function visits() {
  for (const p of U.OW().getPlayers()) {
    for (const s of load()) {
      const K = KINDS[s.k];
      if (!K.title || !inside(s, p.location)) continue;
      if (U.get(p, `v_${s.k}`, false)) continue;
      U.set(p, `v_${s.k}`, true);
      U.title(p, K.title, K.sub, 70);
      U.psound(p, 'note.chime', 1, 0.8);
      if (K.flag) U.set(p, K.flag, true);
    }
  }
}

// 宝を 掘りあてた（宝の地図の 宝箱を あけた・こわした）
export function treasureCheck(p, block) {
  if (block.typeId !== 'minecraft:chest') return;
  const b = block.location;
  const s = load().find((x) => x.k === 'treasure' && x.st === 'done' && x.o[0] + 1 === b.x && x.o[1] === b.y && x.o[2] + 1 === b.z);
  if (!s || s.dug) return;
  s.dug = true;
  save();
  U.set(p, 'dig', true);
  gain(p, 60);
  U.title(p, '§6§lお宝 はっけん！', '', 50);
  U.fxn(p.dimension, 'minecraft:totem_particle', U.add(b, U.v3(0.5, 1, 0.5)), 0.6, 0.6, 0.6, 40);
  U.fxn(p.dimension, 'minecraft:wax_particle', U.add(b, U.v3(0.5, 1, 0.5)), 1, 1, 1, 20);
  U.psound(p, 'random.toast', 1, 1.3);
}

// ================================================================= 地図
function nearestSite(k, l) {
  let best, bd = 1e9;
  for (const s of load()) {
    if (s.k !== k || (k === 'treasure' && s.dug)) continue;
    const dd = Math.hypot(s.x - l.x, s.z - l.z);
    if (dd < bd) { bd = dd; best = s; }
  }
  return bd < 3000 ? best : undefined;
}
function forceSite(k, l) {  // 地図の ための 場所を きめる（土地の 種類は とわない）
  const c = KINDS[k].cell, cx0 = Math.floor(l.x / c), cz0 = Math.floor(l.z / c);
  const min = k === 'treasure' || k === 'town' ? 90 : 160;
  for (let r = 0; r <= 6; r++) {
    /** @type {any[]} */
    const list = [];
    for (let cx = cx0 - r; cx <= cx0 + r; cx++) for (let cz = cz0 - r; cz <= cz0 + r; cz++) {
      if (Math.max(Math.abs(cx - cx0), Math.abs(cz - cz0)) !== r) continue;
      const cand = candidate(k, cx, cz);
      const dd = Math.hypot(cand.x - l.x, cand.z - l.z);
      if (dd < min || overlaps(k, cand.x, cand.z) || nearElder(cand.x, cand.z)) continue;
      list.push([dd, cx, cz, cand]);
    }
    list.sort((a, b) => a[0] - b[0]);
    if (list.length) {
      const [, cx, cz, cand] = list[0];
      U.wset(`c:${k}:${cx}:${cz}`, 1);
      return addSite(k, cand.x, cand.z, true);
    }
  }
  return addSite(k, Math.floor(l.x) + 400, Math.floor(l.z), true);
}
function mapTarget(k, l) { return nearestSite(k, l) ?? forceSite(k, l); }

export function giveMap(p, k) {
  const s = mapTarget(k, p.location);
  const it = new ItemStack(`tsumiki:map_${k}`, 1);
  it.setDynamicProperty('tx', s.x);
  it.setDynamicProperty('tz', s.z);
  it.setLore(['§7手に持つと 目的地の 方角と きょりが わかる']);
  U.give(p, it);
  U.msg(p, `§6》 §l${DATA.maps[k]}§r§f を 手に入れた！ 地図を 手に持つと 場所が わかる。`);
  U.psound(p, 'item.book.page_turn', 1, 1);
  return true;
}

const DIRS = ['南', '南西', '西', '北西', '北', '北東', '東', '南東'];
const ARROWS = ['↑', '↗', '→', '↘', '↓', '↙', '←', '↖'];
export function mapHud(p) {
  const it = U.held(p);
  if (!it || !it.typeId.startsWith('tsumiki:map_')) return;
  const k = it.typeId.slice(12);
  let tx = it.getDynamicProperty('tx'), tz = it.getDynamicProperty('tz');
  if (tx === undefined) {  // 宝箱で 見つけた 地図は ここで 行き先を きめる
    const s = mapTarget(k, p.location);
    it.setDynamicProperty('tx', s.x); it.setDynamicProperty('tz', s.z);
    tx = s.x; tz = s.z;
    U.inv(p)?.setItem(p.selectedSlotIndex, it);
  }
  const dx = tx - p.location.x, dz = tz - p.location.z, dd = Math.hypot(dx, dz);
  if (dd < (k === 'treasure' ? 3 : 20)) {
    U.bar(p, k === 'treasure' ? '§6§lこの 真下を 掘ろう！（しるしの 場所）' : `§a§l${DATA.maps[k]}§r§a の 目的地に ついた！`);
    return;
  }
  const ang = Math.atan2(-dx, dz) * 180 / Math.PI;  // 0=南 90=西
  const dir = DIRS[((Math.round(ang / 45) % 8) + 8) % 8];
  const rel = ang - p.getRotation().y;
  const arrow = ARROWS[((Math.round(rel / 45) % 8) + 8) % 8];
  U.bar(p, `§6${DATA.maps[k]}§f：${dir}へ ${Math.round(dd)}ブロック  §e§l${arrow}`);
}

// ================================================================= しかけブロック
const WAVES = {
  wave_dungeon: [['goblin', 'stoneguard', 'goblin'], ['knight', 'goblin', 'knight'], ['stoneguard', 'mage'], ['goblin', 'goblin', 'knight']],
  wave_ancient: [['warden_g', 'archer', 'ghost'], ['warden_g', 'warden_g'], ['archer', 'ghost', 'ghost']],
  wave_ice: [['icesoldier', 'snowman', 'icesoldier'], ['snowman', 'snowman', 'icesoldier'], ['icesoldier', 'icesoldier']],
  wave_desert: [['mummy', 'mummy', 'scorpion'], ['mummy', 'scorpion', 'scorpion'], ['mummy', 'mummy', 'mummy']],
  wave_tower: [['windspirit', 'windspirit'], ['windspirit', 'ghost', 'ghost'], ['firespirit', 'windspirit'], ['knight', 'windspirit', 'ghost']],
};
const NPCS = {
  weapon: ['§6§l武器屋 ガルド', 3], armor: ['§6§l防具屋 ブレン', 3], item: ['§6§l道具屋 ミル', 2], inn: ['§b§l宿屋の おかみ マーサ', 4],
  map: ['§b§l地図屋 コンパ', 1], priest: ['§b§l神父 ロウ', 2], girl: ['§d§l町むすめ リナ', 0], bard: ['§d§l吟遊詩人 ソラ', 1],
  sage: ['§3§l古代の語り部', 1], rancher: ['§6§l牧場主 ハンナ', 0],
};
const RANGE = { wave_ancient: 10, mimic: 4, boss_ogre: 11, boss_zerg: 12, boss_ice: 12, boss_pharaoh: 12, boss_wind: 12 };
const BOSS_OF = { boss_ogre: 'ogre', boss_zerg: 'zerg', boss_ice: 'icequeen', boss_pharaoh: 'pharaoh', boss_wind: 'tempest' };

export function spotTick(block, kind) {
  const d = block.dimension;
  const c = { x: block.location.x + 0.5, y: block.location.y, z: block.location.z + 0.5 };
  const r = kind.startsWith('npc_') ? 40 : RANGE[kind] ?? 9;
  if (!U.targets(d, c, r).length && !(kind.startsWith('npc_') && d.getPlayers({ location: c, maxDistance: r }).length)) return;
  block.setType('minecraft:air');
  if (WAVES[kind]) {
    U.pick(WAVES[kind]).forEach((m, n) => spawnMon(m, d, { x: c.x + (n - 1) * 1.5, y: c.y, z: c.z + (n % 2) * 1.5 }));
    U.fxn(d, 'minecraft:basic_smoke_particle', U.add(c, U.v3(0, 1, 0)), 1.5, 0.5, 1.5, 30);
    U.sound(d, 'mob.evocation_illager.prepare_summon', c, 1, 0.9);
    U.msgNear(d, c, 16, '§c魔物の むれが あらわれた！');
  } else if (kind === 'mimic') {
    spawnMon('mimic', d, c);
    U.sound(d, 'random.chestopen', c, 1, 0.5);
    U.msgNear(d, c, 16, '§6§l宝箱が……うごいた！？ ミミックだ！');
  } else if (BOSS_OF[kind]) {
    summonBoss(BOSS_OF[kind], d, c, true);
  } else if (kind === 'npc_elder') {
    placeElderAt(d, c);
  } else if (kind.startsWith('npc_')) {
    const role = kind.slice(4), [name, skin] = NPCS[role];
    spawnNpc(d, c, role, name, skin);
  }
}

// ================================================================= 町の人
const who = (role) => `${NPCS[role][0]}§r§f`;
const sayR = (p, role, t) => U.msg(p, `【${who(role)}】${t}`);
const LINES = {
  girl: ['南の 森の 地下には「まものの巣」が あるんだって。奥には 大きな オーガが いるらしいわ！',
    '地図屋の コンパさんは、宝の地図も 売ってるのよ。しるしの 下を 掘ってみて！',
    '宿屋に とまると 体力も 魔力も ぜんぶ 回復するの。マーサさんの シチューは 最高よ！',
    '道具屋で ゾンビの くさった肉や ほねを 買いとってくれるの。エメラルドを かせげるわ。',
    '夜は「いかずちボム」に 気をつけて！ 光る クリーパーは 爆発が 大きいの。'],
  bard: ['♪ 東の 空に ヴァルガ 舞い、炎の 雨が 大地を こがす～',
    '♪ 古代の 都 ルミナス、王は 亡霊と ともに ねむる～ 王冠に いかずち やどり～',
    '♪ 宝箱には ご用心～ ときどき 牙を むく ミミック～',
    '♪ ほねの 騎士は 盾を かまえ、ゴブリンは むれで おそいかかる～',
    '旅の 話を 歌に するのが ぼくの 仕事さ。きみの 冒険も いつか 歌に しよう！'],
  sage: ['ここは かつて 栄えた 都 ルミナス……。王ゼルグは 死してなお 都を まもりつづけて おる。',
    '神殿の 祭壇に 近づけば、王が 目を さますであろう。王冠が 光れば いかずちが ふる。青い輪から はなれるのじゃ。',
    '王を しずめれば、この 都に ふたたび 光が もどるであろう……。',
    'こわれた 家々には、古代の 金貨が ねむっておる。亡霊たちに 気をつけてな。'],
};

function item(id, n = 1, name, ench) {
  const s = new ItemStack(id, n);
  if (name) s.nameTag = name;
  if (ench) U.enchant(s, ench);
  return s;
}
function holyWater() {
  const s = new ItemStack('tsumiki:holy_water', 1);
  s.setLore(['§7のむと 魔力が 30 回復する']);
  return s;
}
const SHOPS = {
  weapon: [['はがねの剣', 3, () => item('minecraft:iron_sword', 1, '§fはがねの剣', { sharpness: 1 })],
    ['かりゅうどの弓', 6, () => item('minecraft:bow', 1, '§aかりゅうどの弓', { power: 2 })],
    ['矢 16本', 1, () => item('minecraft:arrow', 16)],
    ['はやうちボウガン', 7, () => item('minecraft:crossbow', 1, '§aはやうちボウガン', { quick_charge: 2 })],
    ['せいなる剣', 10, () => item('minecraft:diamond_sword', 1, '§bせいなる剣', { sharpness: 3 })],
    ['ほしくだきのハンマー', 16, () => item('minecraft:mace', 1, '§6ほしくだきのハンマー', { density: 2 })]],
  armor: [['鉄のかぶと', 3, () => item('minecraft:iron_helmet')], ['鉄のよろい', 5, () => item('minecraft:iron_chestplate')],
    ['鉄のすねあて', 4, () => item('minecraft:iron_leggings')], ['鉄のくつ', 2, () => item('minecraft:iron_boots')],
    ['うろこの盾', 2, () => item('minecraft:shield', 1, '§fうろこの盾')],
    ['まもりのよろい', 14, () => item('minecraft:diamond_chestplate', 1, '§bまもりのよろい', { protection: 2 })]],
  item: [['やくそう', 1, () => herb(1)], ['じょうやくそう', 3, () => herb(1, true)], ['まほうのせいすい', 2, holyWater],
    ['パン 6こ', 1, () => item('minecraft:bread', 6)], ['たいまつ 16本', 1, () => item('minecraft:torch', 16)],
    ['金のにんじん 4こ', 2, () => item('minecraft:golden_carrot', 4)], ['ロケット花火 8こ', 2, () => item('minecraft:firework_rocket', 8)]],
  rancher: DATA.mounts.map((m) => [`よびぶえ：${m.name}`, m.price, () => whistle(m.id)]),
};
const BUYBACK = [['くさった肉 16こ', 'minecraft:rotten_flesh', 16], ['ほね 12こ', 'minecraft:bone', 12], ['いと 8こ', 'minecraft:string', 8], ['火薬 6こ', 'minecraft:gunpowder', 6]];
const emeralds = (p) => U.count(p, 'minecraft:emerald');
function pay(p, n) {
  if (!U.take(p, 'minecraft:emerald', n)) { U.msg(p, '§cエメラルドが たりない……。'); U.psound(p, 'note.bass', 1, 0.6); return false; }
  return true;
}

async function shop(p, role) {
  const list = SHOPS[role];
  const extra = role === 'item' ? BUYBACK : [];
  const f = new ActionFormData().title(NPCS[role][0]).body(`いらっしゃい！\n§aもっている エメラルド：${emeralds(p)} こ`);
  for (const [nm, price] of list) f.button(`§l${nm}§r\nエメラルド ${price}`);
  for (const [nm] of extra) f.button(`§l${nm} を 売る§r\nエメラルド 1 に なる`);
  const r = await f.show(p);
  if (r.canceled || r.selection === undefined) return;
  if (r.selection < list.length) {
    const [nm, price, make] = list[r.selection];
    if (pay(p, price)) { U.give(p, make()); U.msg(p, `§a${nm} を 買った！`); U.psound(p, 'random.orb', 1, 1.2); }
  } else {
    const [nm, id, n] = extra[r.selection - list.length];
    if (U.take(p, id, n)) { U.giveId(p, 'minecraft:emerald', 1); U.msg(p, `§a${nm} を 売って エメラルドを 1こ もらった。`); U.psound(p, 'random.orb', 1, 1.2); }
    else U.msg(p, '§cもちものが たりない……。');
  }
  return shop(p, role);
}

async function inn(p) {
  sayR(p, 'inn', 'いらっしゃい！ 宿屋へ ようこそ。');
  const r = await new ActionFormData().title('§b§l宿屋')
    .body('マーサ「旅の おかた、ようこそ！ ひと晩 エメラルド 2つ だよ。体力も 魔力も すっかり 元気に なるよ。ここで 目ざめるように なるからね。」')
    .button('§aとまる（エメラルド 2）').button('やめる').show(p);
  if (r.canceled || r.selection !== 0 || !pay(p, 2)) return;
  U.healthOf(p)?.resetToMaxValue();
  U.effect(p, 'saturation', 1, 10);
  U.effect(p, 'regeneration', 30, 1);
  U.set(p, 'mp', mpMax(p));
  try { p.setSpawnPoint({ ...p.location, dimension: p.dimension }); } catch { }
  if (world.getTimeOfDay() >= 12500) world.setTimeOfDay(0);
  U.title(p, '§eおはようございます', 'ぐっすり 眠って 体力も 魔力も 元どおり！', 60);
  U.psound(p, 'note.bell', 1, 0.8); U.later(6, () => U.psound(p, 'note.bell', 1, 1.2)); U.later(12, () => U.psound(p, 'note.chime', 1, 1.6));
  U.msg(p, '§7（この 宿屋が 復活地点に なった）');
}

const MAPSHOP = [['treasure', 3, '赤い しるしを 掘ってみよう'], ['dungeon', 5, '地下ダンジョン。奥に 巣の主 オーガ'], ['ancient', 10, 'ねむれる 古代王の 都'],
  ['icecastle', 8, '雪国の 城。こおりの女王 セリシア'], ['pyramid', 8, '砂漠の 王墓。ファラオ アンク'], ['tower', 12, '9階だての 塔。かぜの王 テンペスト'], ['town', 2, 'ほかの 町を さがす']];
async function mapShop(p) {
  sayR(p, 'map', 'やあ、冒険者さん。地図は いらないかい？');
  const f = new ActionFormData().title('§b§l地図屋').body(`コンパ「どこへでも 案内するよ。地図を 手に持てば、目的地の 方角が わかるのさ。」\n§aもっている エメラルド：${emeralds(p)} こ`);
  for (const [k, price, tip] of MAPSHOP) f.button(`§l${k === 'town' ? 'べつの 交易の町への地図' : DATA.maps[k]}§r（エメラルド ${price}）\n§8${tip}`);
  const r = await f.show(p);
  if (r.canceled || r.selection === undefined) return;
  const [k, price] = MAPSHOP[r.selection];
  if (pay(p, price)) giveMap(p, k);
}

const BAD = ['poison', 'wither', 'slowness', 'weakness', 'hunger', 'mining_fatigue', 'blindness', 'darkness', 'nausea'];
async function priest(p) {
  sayR(p, 'priest', 'よくぞ 来られました。神の ご加護を。');
  const r = await new ActionFormData().title('§b§l教会').body('ロウ「迷える 子よ、なにを のぞみますか？」')
    .button('§aどく・のろいを はらう（無料）').button('§b役職を かえる').button('§eつよさを みる').show(p);
  if (r.canceled) return;
  if (r.selection === 0) {
    for (const e of BAD) { try { p.removeEffect(e); } catch { } }
    U.fxn(p.dimension, 'minecraft:endrod', U.add(p.location, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 30);
    U.psound(p, 'beacon.activate', 1, 1.5);
    sayR(p, 'priest', 'わるいものは はらわれました。ゆきなさい。');
  } else if (r.selection === 1) return jobMenu(p);
  else if (r.selection === 2) return new ActionFormData().title('§6§lつよさ').body(statusText(p)).button('とじる').show(p);
}

export async function npcTalk(p, npc) {
  const role = npc.getDynamicProperty('role');
  U.psound(p, 'mob.villager.idle', 1, 1);
  if (role === 'elder') return elderTalk(p, npc);
  if (SHOPS[role]) return shop(p, role);
  if (role === 'inn') return inn(p);
  if (role === 'map') return mapShop(p);
  if (role === 'priest') return priest(p);
  if (LINES[role]) return sayR(p, role, U.pick(LINES[role]));
}

// ================================================================= 乗り物
const MOUNT = {
  horse: { id: 'minecraft:horse', ev: 'minecraft:spawn_tame_adult', gear: { saddle: 'saddle', body: 'golden_horse_armor' }, speed: 1, jump: 1, desc: '風のように はしる 名馬。ジャンプも 高い', trail: 'minecraft:white_smoke_particle', c: '§6' },
  camel: { id: 'minecraft:camel', ev: 'minecraft:spawn_adult', gear: { saddle: 'saddle' }, desc: '2人で 乗れる。ダッシュで 大きく とびだす', trail: 'minecraft:falling_dust_sand_particle', c: '§e' },
  bonehorse: { id: 'minecraft:skeleton_horse', gear: {}, speed: 2, desc: 'いちばん 速い。水の中も へっちゃら', trail: 'minecraft:soul_particle', c: '§f' },
  nautilus: { id: 'minecraft:nautilus', ev: 'minecraft:spawn_tame_adult', gear: { saddle: 'saddle' }, desc: '海の 中を すいすい 泳ぐ', trail: 'minecraft:basic_bubble_particle', c: '§3' },
  whale: { id: 'minecraft:happy_ghast', ev: 'minecraft:spawn_adult', gear: { body: 'light_blue_harness' }, desc: '空を とぶ 大きな くじら。4人まで 乗れる', trail: 'minecraft:endrod', c: '§b' },
};
const mname = (k) => DATA.mounts.find((m) => m.id === k).name;
function whistle(k) {
  const s = new ItemStack(`tsumiki:ride_${k}`, 1);
  s.setLore([`§7${MOUNT[k].desc}`, '§8手に持って 使うと よべる']);
  return s;
}
export function giveWhistle(p, k) {
  U.give(p, whistle(k));
  U.msg(p, `§6》 よびぶえ：${MOUNT[k].c}§l${mname(k)}§r§f を 手に入れた！ 手に持って 使うと よべる。`);
}
const rideCd = new Map(), idle = new Map();
export function useWhistle(p, k) {
  if ((rideCd.get(p.id) ?? 0) > system.currentTick) return U.bar(p, '§7まだ よべない……');
  if (p.getComponent('minecraft:riding')) return U.bar(p, '§7いまは 乗っている');
  rideCd.set(p.id, system.currentTick + 30);
  const old = U.get(p, 'mount', '');
  if (old) { const e = world.getEntity(old); if (U.valid(e)) { U.fxn(e.dimension, 'minecraft:white_smoke_particle', e.location, 0.6, 0.6, 0.6, 15); e.remove(); } }
  const M = MOUNT[k], d = p.dimension;
  let m;
  try { m = M.ev ? d.spawnEntity(M.id, p.location, { spawnEvent: M.ev }) : d.spawnEntity(M.id, p.location); } catch (e) { console.warn(`[つみき] ${e}`); return; }
  try { m.getComponent('minecraft:tamemount')?.tameToPlayer(false, p); } catch { }
  try { m.getComponent('minecraft:tameable')?.tame(p); } catch { }
  U.equipMob(m, M.gear);
  m.nameTag = `${M.c}§l${mname(k)}`;
  m.setDynamicProperty('owner', p.id);
  m.setDynamicProperty('mk', k);
  U.set(p, 'mount', m.id);
  idle.set(m.id, 0);
  U.later(2, () => { try { m.getComponent('minecraft:rideable')?.addRider(p); } catch { } });
  U.fxn(d, 'minecraft:white_smoke_particle', U.add(p.location, U.v3(0, 1, 0)), 0.8, 0.8, 0.8, 30);
  U.fxn(d, 'minecraft:totem_particle', U.add(p.location, U.v3(0, 1, 0)), 0.6, 0.6, 0.6, 20);
  U.sound(d, 'horn.call.0', p.location, 0.6, 1.4);
}
export function mountTick() {
  for (const p of world.getPlayers()) {
    const id = U.get(p, 'mount', '');
    if (!id) continue;
    const m = world.getEntity(id);
    if (!U.valid(m)) { U.set(p, 'mount', ''); continue; }
    const k = m.getDynamicProperty('mk'), M = MOUNT[k];
    let ridden = false;
    try { ridden = (m.getComponent('minecraft:rideable')?.getRiders() ?? []).some((r) => r.id === p.id); } catch { }
    if (ridden) {
      idle.set(id, 0);
      U.fxn(m.dimension, M.trail, U.add(m.location, U.v3(0, k === 'whale' ? -1 : 0.3, 0)), 0.4, 0.1, 0.4, 2);
      if (M.speed) U.effect(m, 'speed', 1.5, M.speed);
      if (M.jump) U.effect(m, 'jump_boost', 1.5, M.jump);
    } else {
      const t = (idle.get(id) ?? 0) + 1;
      idle.set(id, t);
      if (t >= 240) { U.fxn(m.dimension, 'minecraft:white_smoke_particle', m.location, 0.6, 0.6, 0.6, 15); m.remove(); U.set(p, 'mount', ''); }
    }
  }
}
