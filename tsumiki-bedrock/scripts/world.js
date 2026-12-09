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
  capital: { dy: 0, surface: true, biomes: [], title: '§6§l始まりの王都　アルテア', sub: 'みんなが帰る町。お店も宿屋もある' },
  town: { cell: 640, dy: 0, surface: true, biomes: FLAT, title: '§a§l交易の町　ベルン', sub: 'お店・宿屋・地図屋がある安全な町', flag: 'town' },
  dungeon: { cell: 416, dy: -14, surface: false, biomes: LAND, title: '§c§l魔物の巣', sub: '奥には巣の主が潜んでいる……' },
  ancient: { cell: 896, dy: 0, surface: true, biomes: ['desert', 'savanna', 'plains', 'mesa', 'ice_plains', 'meadow', 'jungle_edge'], title: '§b§l古代都市　ルミナス', sub: '眠れる王の都' },
  treasure: { cell: 288, dy: -2, surface: false, biomes: [...LAND, 'beach', 'cold_beach', 'stone_beach'] },
  icecastle: { cell: 640, dy: 0, surface: true, biomes: ['ice_plains', 'cold_taiga', 'ice_plains_spikes', 'snowy_slopes', 'grove', 'frozen_peaks'], title: '§b§l氷の城', sub: '女王セリシアの住む永遠の冬' },
  pyramid: { cell: 640, dy: 0, surface: true, biomes: ['desert', 'desert_hills', 'mesa', 'mesa_bryce'], title: '§6§l砂漠の大ピラミッド', sub: 'ファラオが眠る王墓' },
  tower: { cell: 704, dy: 0, surface: true, biomes: ['plains', 'meadow', 'extreme_hills', 'savanna', 'cherry_grove', 'forest', 'sunflower_plains', 'birch_forest'], title: '§f§l天空の塔', sub: '9階の屋上に風の王がいる' },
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
  U.msg(p, '§6始まりの王都を建てています……少し待ってね。');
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
  } catch (e) { console.warn(`[つみき] ${s.k}を置けなかった: ${e}`); return; }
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
  U.msgAll('§6§l始まりの王都　アルテアができた！§r§fここがみんなの復活地点です。広場の村長ポルカに話し掛けよう。');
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
  U.title(p, '§6§lお宝発見！', '', 50);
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
  it.setLore(['§7手に持つと目的地の方角と距離が分かる']);
  U.give(p, it);
  U.msg(p, `§6§l${DATA.maps[k]}§r§fを手に入れた！地図を手に持つと場所が分かる。`);
  U.psound(p, 'item.book.page_turn', 1, 1);
  return true;
}

const DIRS = ['南', '南西', '西', '北西', '北', '北東', '東', '南東'];
const ARROWS = ['正面', '右前', '右', '右後ろ', '後ろ', '左後ろ', '左', '左前'];  // 向いている方から見た向き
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
    U.actionbar(p, k === 'treasure' ? '§6§lこの真下を掘ろう！（印の場所）' : `§a§l${DATA.maps[k]}§r§aの目的地に着いた！`);
    return;
  }
  const ang = Math.atan2(-dx, dz) * 180 / Math.PI;  // 0=南 90=西
  const dir = DIRS[((Math.round(ang / 45) % 8) + 8) % 8];
  const rel = ang - p.getRotation().y;
  const arrow = ARROWS[((Math.round(rel / 45) % 8) + 8) % 8];
  U.actionbar(p, `§6${DATA.maps[k]}§f：${dir}へ ${Math.round(dd)}ブロック（§e§l${arrow}§r§f）`);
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
  weapon: ['§6§l武器屋　ガルド', 3], armor: ['§6§l防具屋　ブレン', 3], item: ['§6§l道具屋　ミル', 2], inn: ['§b§l宿屋のおかみ　マーサ', 4],
  map: ['§b§l地図屋　コンパ', 1], priest: ['§b§l神父　ロウ', 2], girl: ['§d§l町娘　リナ', 0], bard: ['§d§l吟遊詩人　ソラ', 1],
  sage: ['§3§l古代の語り部', 1], rancher: ['§6§l牧場主　ハンナ', 0],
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
    U.msgNear(d, c, 16, '§c魔物の群れが現れた！');
  } else if (kind === 'mimic') {
    spawnMon('mimic', d, c);
    U.sound(d, 'random.chestopen', c, 1, 0.5);
    U.msgNear(d, c, 16, '§6§l宝箱が……動いた！？ミミックだ！');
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
  girl: ['南の森の地下には「魔物の巣」があるんだって。奥には大きなオーガがいるらしいわ！',
    '地図屋のコンパさんは、宝の地図も売ってるのよ。印の下を掘ってみて！',
    '宿屋に泊まると体力も魔力も全部回復するの。マーサさんのシチューは最高よ！',
    '道具屋でゾンビの腐った肉や骨を買い取ってくれるの。エメラルドを稼げるわ。',
    '夜は「雷ボム」に気をつけて！光るクリーパーは爆発が大きいの。'],
  bard: ['東の空にヴァルガ舞い、炎の雨が大地を焦がす……',
    '古代の都ルミナス、王は亡霊とともに眠る。王冠に雷宿り……',
    '宝箱にはご用心。ときどき牙をむくミミック……',
    '骨の騎士は盾を構え、ゴブリンは群れで襲いかかる……',
    '旅の話を歌にするのが僕の仕事さ。君の冒険もいつか歌にしよう！'],
  sage: ['ここはかつて栄えた都ルミナス……。王ゼルグは死してなお都を守りつづけておる。',
    '神殿の祭壇に近づけば、王が目を覚ますであろう。王冠が光れば雷が降る。青い輪から離れるのじゃ。',
    '王を鎮めれば、この都に再び光が戻るであろう……。',
    '壊れた家々には、古代の金貨が眠っておる。亡霊たちに気をつけてな。'],
};

function item(id, n = 1, name, ench) {
  const s = new ItemStack(id, n);
  if (name) s.nameTag = name;
  if (ench) U.enchant(s, ench);
  return s;
}
function holyWater() {
  const s = new ItemStack('tsumiki:holy_water', 1);
  s.setLore(['§7飲むと魔力が 30 回復する']);
  return s;
}
const T = (n) => `textures/items/${n}`;
// 品物：[名前, 値段, 作る, 絵, 説明, まとめ買いできるか]
/** @type {Record<string, any[]>} */
const SHOPS = {
  weapon: [['鋼の剣', 3, () => item('minecraft:iron_sword', 1, '§f鋼の剣', { sharpness: 1 }), T('iron_sword'), '鍛えた鋼の剣。よく切れる。§7（鋭さ I）'],
    ['狩人の弓', 6, () => item('minecraft:bow', 1, '§a狩人の弓', { power: 2 }), T('bow_standby'), '遠くの魔物を狙い撃つ弓。§7（射撃ダメージ増加 II）'],
    ['矢 16本', 1, () => item('minecraft:arrow', 16), T('arrow'), '弓とボウガンで使う矢。', true],
    ['早撃ちボウガン', 7, () => item('minecraft:crossbow', 1, '§a早撃ちボウガン', { quick_charge: 2 }), T('crossbow_standby'), '素早く矢を込められるボウガン。§7（高速装填 II）'],
    ['聖なる剣', 10, () => item('minecraft:diamond_sword', 1, '§b聖なる剣', { sharpness: 3 }), T('diamond_sword'), '光を宿したダイヤの剣。§7（鋭さ III）'],
    ['星砕きのハンマー', 16, () => item('minecraft:mace', 1, '§6星砕きのハンマー', { density: 2 }), T('mace'), '高く跳んで叩きつけると大ダメージ。§7（重撃 II）']],
  armor: [['鉄の兜', 3, () => item('minecraft:iron_helmet'), T('iron_helmet'), '頭を守る鉄の兜。'],
    ['鉄の鎧', 5, () => item('minecraft:iron_chestplate'), T('iron_chestplate'), '体を守る鉄の鎧。一番守りが固い。'],
    ['鉄のすね当て', 4, () => item('minecraft:iron_leggings'), T('iron_leggings'), '足を守る鉄のすね当て。'],
    ['鉄の靴', 2, () => item('minecraft:iron_boots'), T('iron_boots'), '足元を守る鉄の靴。'],
    ['鱗の盾', 2, () => item('minecraft:shield', 1, '§f鱗の盾'), T('tsumiki/shop_shield'), '構えると矢も攻撃も防げる。'],
    ['守りの鎧', 14, () => item('minecraft:diamond_chestplate', 1, '§b守りの鎧', { protection: 2 }), T('diamond_chestplate'), '祝福されたダイヤの鎧。§7（ダメージ軽減 II）']],
  item: [['薬草', 1, () => herb(1), T('potion_bottle_heal'), '飲むと体力が回復する。', true],
    ['上薬草', 3, () => herb(1, true), T('potion_bottle_heal'), '体力が大きく回復する。', true],
    ['魔法の聖水', 2, holyWater, T('potion_bottle_drinkable'), '飲むと魔力が 30 回復する。', true],
    ['パン 6個', 1, () => item('minecraft:bread', 6), T('bread'), '旅のお供。お腹が膨れる。', true],
    ['松明 16本', 1, () => item('minecraft:torch', 16), 'textures/blocks/torch_on', '暗い洞窟やダンジョンを照らす。', true],
    ['金のにんじん 4個', 2, () => item('minecraft:golden_carrot', 4), T('carrot_golden'), 'とても栄養がある。', true],
    ['ロケット花火 8個', 2, () => item('minecraft:firework_rocket', 8), T('fireworks'), 'エリトラで飛ぶときの加速に。', true]],
  get rancher() { return DATA.mounts.map((m) => [`呼び笛：${m.name}`, m.price, () => whistle(m.id), m.tex, MOUNT[m.id].desc]); },
};
const SHOP_LOOK = {  // 看板と あいさつ
  weapon: ['剣と弓の店', ['いらっしゃい！今日もいい鋼が入ってるぜ。', 'よう、冒険者。魔物退治には良い武器が一番だ。', '腕が鳴るだろう？好きなのを選びな。']],
  armor: ['鎧と盾の店', ['守りを固めれば、強い魔物も怖くないさ。', 'いらっしゃい。寸法はぴったりに合わせるよ。', '命あっての冒険だ。しっかり守っていきな。']],
  item: ['旅の道具屋', ['いらっしゃいませ！旅の支度はお任せください。', '薬草は多めに持っていくと安心ですよ。', '魔物の落とし物、買い取りますよ！']],
  rancher: ['ハンナの牧場', ['うちの子たちはみんな良い子だよ。', '笛を吹けば、どこにいても駆けつけてくれるよ。', '乗り物があれば、遠くの町もすぐさ。']],
};
/** @type {any[]} */
const BUYBACK = [['腐った肉 16個', 'minecraft:rotten_flesh', 16, T('rotten_flesh')], ['骨 12個', 'minecraft:bone', 12, T('bone')],
  ['糸 8個', 'minecraft:string', 8, T('string')], ['火薬 6個', 'minecraft:gunpowder', 6, T('gunpowder')]];
const emeralds = (p) => U.count(p, 'minecraft:emerald');
function pay(p, n) {
  if (!U.take(p, 'minecraft:emerald', n)) { U.msg(p, '§cエメラルドが足りない……'); U.psound(p, 'note.bass', 1, 0.6); return false; }
  return true;
}
function purse(p) { return `§a所持エメラルド　§l${emeralds(p)}§r§a 個`; }
/** 買えたときの 演出 */
function bought(p, nm) {
  U.msg(p, `§a${nm}を買った！`);
  U.psound(p, 'random.orb', 1, 1.2);
  U.later(3, () => U.psound(p, 'note.pling', 0.8, 1.6));
  U.fxn(p.dimension, 'minecraft:villager_happy', U.add(p.location, U.v3(0, 1.2, 0)), 0.5, 0.5, 0.5, 10);
}

async function shop(p, role) {
  const list = SHOPS[role];
  const extra = role === 'item' ? BUYBACK : [];
  const [sign, hello] = SHOP_LOOK[role];
  const have = emeralds(p);
  const f = new ActionFormData().title(`§l${sign}`)
    .header(`${NPCS[role][0]}`)
    .label(`§f「${U.pick(hello)}」`)
    .label(purse(p))
    .divider()
    .header('§l品物');
  for (const [nm, price, , icon] of list) {
    const ok = have >= price;
    f.button(`${ok ? '§0' : '§8'}§l${nm}§r\n${ok ? '§2' : '§c'}エメラルド ${price}`, icon);
  }
  if (extra.length) {
    f.divider().header('§l買い取り').label('§7魔物の落とし物を、エメラルド 1個と交換します');
    for (const [nm, id, n, icon] of extra) {
      const h = U.count(p, id);
      f.button(`${h >= n ? '§0' : '§8'}§l${nm}を売る§r\n§8手持ち ${h}個`, icon);
    }
  }
  f.divider().button('§lお店を出る', 'textures/items/emerald');
  const r = await U.showForm(p, f);
  if (!r || r.canceled || r.selection === undefined) return;
  if (r.selection < list.length) return goods(p, role, r.selection);
  if (r.selection < list.length + extra.length) {
    const [nm, id, n] = extra[r.selection - list.length];
    if (U.take(p, id, n)) {
      U.giveId(p, 'minecraft:emerald', 1);
      U.msg(p, `§a${nm}を売ってエメラルドを 1個もらった。`);
      U.psound(p, 'random.orb', 1, 1.2);
    } else { U.msg(p, '§c持ち物が足りない……'); U.psound(p, 'note.bass', 1, 0.6); }
    return shop(p, role);
  }
}

/** 品物の 詳しい 画面 */
async function goods(p, role, i) {
  const [nm, price, make, icon, desc, multi] = SHOPS[role][i];
  const have = emeralds(p);
  const f = new ActionFormData().title(`§l${SHOP_LOOK[role][0]}`)
    .header(`§l${nm}`)
    .label(`§f${desc}`)
    .divider()
    .label(`§e値段　§lエメラルド ${price}§r\n${purse(p)}`);
  /** @type {[number, string][]} */
  const opts = [[1, `§l買う§r\n${have >= price ? '§2' : '§c'}エメラルド ${price}`]];
  if (multi) opts.push([5, `§l5つまとめて買う§r\n${have >= price * 5 ? '§2' : '§c'}エメラルド ${price * 5}`]);
  for (const [, t] of opts) f.button(t, icon);
  f.button('§l他の品物を見る', 'textures/items/book_normal');
  const r = await U.showForm(p, f);
  if (!r || r.canceled || r.selection === undefined) return;
  const o = opts[r.selection];
  if (o && pay(p, price * o[0])) {
    for (let k = 0; k < o[0]; k++) U.give(p, make());
    bought(p, o[0] > 1 ? `${nm}（5つ）` : nm);
  }
  return shop(p, role);
}

async function inn(p) {
  sayR(p, 'inn', 'いらっしゃい！宿屋へようこそ。');
  const r = await U.showForm(p, new ActionFormData().title('§b§l宿屋')
    .body('マーサ「旅のお方、ようこそ！一晩エメラルド 2つだよ。体力も魔力もすっかり元気になるよ。ここで目覚めるようになるからね。」')
    .button('§a§l泊まる§r\n§2エメラルド 2', 'textures/items/bed_red').button('§lやめる', 'textures/items/emerald'));
  if (!r || r.canceled || r.selection !== 0 || !pay(p, 2)) return;
  U.healthOf(p)?.resetToMaxValue();
  U.effect(p, 'saturation', 1, 10);
  U.effect(p, 'regeneration', 30, 1);
  U.set(p, 'mp', mpMax(p));
  try { p.setSpawnPoint({ ...p.location, dimension: p.dimension }); } catch { }
  if (world.getTimeOfDay() >= 12500) world.setTimeOfDay(0);
  U.title(p, '§eおはようございます', 'ぐっすり眠って体力も魔力も元通り！', 60);
  U.psound(p, 'note.bell', 1, 0.8); U.later(6, () => U.psound(p, 'note.bell', 1, 1.2)); U.later(12, () => U.psound(p, 'note.chime', 1, 1.6));
  U.msg(p, '§7（この宿屋が復活地点になった）');
}

const MAPSHOP = [['treasure', 3, '赤い印を掘ってみよう'], ['dungeon', 5, '地下ダンジョン。奥に巣の主オーガ'], ['ancient', 10, '眠れる古代王の都'],
  ['icecastle', 8, '雪国の城。氷の女王セリシア'], ['pyramid', 8, '砂漠の王墓。ファラオアンク'], ['tower', 12, '9階建ての塔。風の王テンペスト'], ['town', 2, '他の町を探す']];
async function mapShop(p) {
  sayR(p, 'map', 'やあ、冒険者さん。地図はいらないかい？');
  const f = new ActionFormData().title('§b§l地図屋').body(`コンパ「どこへでも案内するよ。地図を手に持てば、目的地の方角が分かるのさ。」\n§a持っているエメラルド：${emeralds(p)}個`);
  for (const [k, price, tip] of MAPSHOP) f.button(`§l${k === 'town' ? '別の交易の町への地図' : DATA.maps[k]}§r　§2エメラルド ${price}\n§8${tip}`, k === 'treasure' ? 'textures/items/map_filled' : 'textures/items/map_empty');
  const r = await U.showForm(p, f);
  if (!r || r.canceled || r.selection === undefined) return;
  const [k, price] = MAPSHOP[r.selection];
  if (pay(p, price)) giveMap(p, k);
}

const BAD = ['poison', 'wither', 'slowness', 'weakness', 'hunger', 'mining_fatigue', 'blindness', 'darkness', 'nausea'];
async function priest(p) {
  sayR(p, 'priest', 'よくぞ来られました。神のご加護を。');
  const r = await U.showForm(p, new ActionFormData().title('§b§l教会').body('ロウ「迷える子よ、何を望みますか？」')
    .button('§2§l毒・呪いを払う§r\n§8無料', 'textures/items/totem').button('§1§l役職を変える', 'textures/items/book_enchanted').button('§6§l強さを見る', 'textures/items/book_writable'));
  if (!r || r.canceled) return;
  if (r.selection === 0) {
    for (const e of BAD) { try { p.removeEffect(e); } catch { } }
    U.fxn(p.dimension, 'minecraft:endrod', U.add(p.location, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 30);
    U.psound(p, 'beacon.activate', 1, 1.5);
    sayR(p, 'priest', '悪いものは払われました。行きなさい。');
  } else if (r.selection === 1) return jobMenu(p);
  else if (r.selection === 2) return U.showForm(p, new ActionFormData().title('§6§l強さ').body(statusText(p)).button('閉じる'));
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
  horse: { id: 'minecraft:horse', ev: 'minecraft:spawn_tame_adult', gear: { saddle: 'saddle', body: 'golden_horse_armor' }, speed: 1, jump: 1, desc: '風のように走る名馬。ジャンプも高い', trail: 'minecraft:white_smoke_particle', c: '§6' },
  camel: { id: 'minecraft:camel', ev: 'minecraft:spawn_adult', gear: { saddle: 'saddle' }, desc: '2人で乗れる。ダッシュで大きく飛び出す', trail: 'minecraft:falling_dust_sand_particle', c: '§e' },
  bonehorse: { id: 'minecraft:skeleton_horse', gear: {}, speed: 2, desc: '一番速い。水の中もへっちゃら', trail: 'minecraft:soul_particle', c: '§f' },
  nautilus: { id: 'minecraft:nautilus', ev: 'minecraft:spawn_tame_adult', gear: { saddle: 'saddle' }, desc: '海の中をすいすい泳ぐ', trail: 'minecraft:basic_bubble_particle', c: '§3' },
  whale: { id: 'minecraft:happy_ghast', ev: 'minecraft:spawn_adult', gear: { body: 'light_blue_harness' }, desc: '空を飛ぶ大きなくじら。4人まで乗れる', trail: 'minecraft:endrod', c: '§b' },
};
const mname = (k) => DATA.mounts.find((m) => m.id === k).name;
function whistle(k) {
  const s = new ItemStack(`tsumiki:ride_${k}`, 1);
  s.setLore([`§7${MOUNT[k].desc}`, '§8手に持って使うと呼べる']);
  return s;
}
export function giveWhistle(p, k) {
  U.give(p, whistle(k));
  U.msg(p, `§6呼び笛：${MOUNT[k].c}§l${mname(k)}§r§fを手に入れた！手に持って使うと呼べる。`);
}
const rideCd = new Map(), idle = new Map();
export function useWhistle(p, k) {
  if ((rideCd.get(p.id) ?? 0) > system.currentTick) return U.bar(p, '§7まだ呼べない……');
  if (p.getComponent('minecraft:riding')) return U.bar(p, '§7今は乗っている');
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
