// 幻想の バイオーム：妖精の森・魔の森・白銀の森・毒の沼
// 色と きりは リソースパックが かえる。ここでは かざり・ただよう 光・魔物・あいさつを うけもつ
import { world, BlockVolume } from '@minecraft/server';
import { DATA } from './data.js';
import * as U from './util.js';
import { spawnMon } from './mobs.js';
import { nearSite } from './world.js';

/** @type {Record<string, string>} バイオームid -> 幻想の 種類 */
const BIOME_OF = {};
for (const [k, F] of Object.entries(DATA.fantasy)) for (const b of F.biomes) BIOME_OF[b] = k;

export const FANTASY = {
  fairy: {
    title: '§d§l妖精の森', sub: 'ようせいたちが あそぶ ひかりの 森',
    mobs: ['pixie', 'pixie', 'shroom'], strong: 'treant',
    deco: [['fairy_shroom', 3], ['fairy_shroom_s', 4], ['fairy_crystal', 3]], decoChance: 0.6,
    ground: { from: ['minecraft:grass_block'], to: 'minecraft:moss_block', top: ['minecraft:pink_petals', 'minecraft:allium', 'minecraft:lily_of_the_valley', 'minecraft:red_mushroom'] },
    amb(d, c) {
      U.dust(d, c, 1, 0.5, 0.85);
      U.dust(d, U.add(c, U.v3(1.5, 0.5, -1)), 0.4, 1, 1);
      if (Math.random() < 0.4) U.fx(d, 'minecraft:villager_happy', U.add(c, U.v3(-1, 1, 1)));
    },
  },
  dark: {
    title: '§5§l魔の森', sub: '日の光も とどかない のろわれた 森',
    mobs: ['shadowbeast', 'wisp', 'wisp'], strong: 'darkknight',
    deco: [['dark_spire', 3], ['dark_shroom', 4]], decoChance: 0.55,
    ground: { from: ['minecraft:grass_block', 'minecraft:podzol'], to: 'minecraft:mycelium', top: ['minecraft:brown_mushroom', 'minecraft:red_mushroom'] },
    amb(d, c) {
      U.dust(d, c, 0.55, 0.1, 0.75);
      if (Math.random() < 0.5) U.fx(d, 'minecraft:soul_particle', U.add(c, U.v3(1, 0, -1)));
      if (Math.random() < 0.3) U.fx(d, 'minecraft:sculk_soul_particle', U.add(c, U.v3(-1, 0.5, 1)));
    },
  },
  silver: {
    title: '§f§l白銀の森', sub: 'しろがねに かがやく しずかな 森',
    mobs: ['silverbug', 'icefairy', 'icefairy'], strong: 'silverknight',
    deco: [['silver_crystal', 3], ['silver_lamp', 4]], decoChance: 0.6,
    ground: { from: ['minecraft:grass_block'], to: 'minecraft:snow', top: [] },
    amb(d, c) {
      U.fx(d, 'minecraft:snowflake_particle', c);
      if (Math.random() < 0.5) U.fx(d, 'minecraft:endrod', U.add(c, U.v3(1, 0.5, 1)));
    },
  },
  swamp: {
    title: '§2§l毒の沼', sub: 'どくの きりが たちこめる 沼地',
    mobs: ['toxslime', 'bogman', 'toxslime'], strong: 'bogwitch',
    deco: [['swamp_bones', 3], ['swamp_shroom', 4]], decoChance: 0.5,
    ground: { from: ['minecraft:grass_block', 'minecraft:dirt'], to: 'minecraft:mud', top: ['minecraft:brown_mushroom', 'minecraft:deadbush'] },
    amb(d, c) {
      U.dust(d, c, 0.45, 0.95, 0.1);
      U.dust(d, U.add(c, U.v3(-1.2, -0.5, 0.8)), 0.6, 0.8, 0.1);
      if (Math.random() < 0.3) U.fx(d, 'minecraft:basic_smoke_particle', U.add(c, U.v3(0.5, -1, 0.5)));
    },
  },
};

/** その 場所の 幻想バイオーム（なければ undefined） */
export function fantasyAt(dim, loc) {
  if (dim.id !== 'minecraft:overworld') return undefined;
  try { return BIOME_OF[dim.getBiome(loc).id]; } catch { return undefined; }
}

// ---------------------------------------------------------------- あいさつ と ただよう 光（10tickごと）
const here = new Map();
export function fantasyPlayerTick(p) {
  const d = p.dimension;
  const k = fantasyAt(d, p.location);
  const was = here.get(p.id);
  if (k !== was) {
    here.set(p.id, k);
    if (k) {
      const F = FANTASY[k];
      U.title(p, F.title, F.sub, 50);
      U.psound(p, k === 'dark' ? 'ambient.cave' : 'random.levelup', 0.5, k === 'dark' ? 0.8 : 1.6);
    }
  }
  if (!k) return;
  const F = FANTASY[k];
  for (let i = 0; i < 3; i++) {
    const c = U.add(p.location, U.v3(Math.random() * 16 - 8, Math.random() * 4 + 0.5, Math.random() * 16 - 8));
    F.amb(d, c);
  }
}

// ---------------------------------------------------------------- その 森の 魔物（20秒ごと）
export function fantasySpawnTick() {
  const d = U.OW();
  for (const p of d.getPlayers()) {
    const k = fantasyAt(d, p.location);
    if (!k || Math.random() > 0.5) continue;
    let near = 0;
    try { near = d.getEntities({ location: p.location, maxDistance: 32, families: ['tk_mon'] }).length; } catch { }
    if (near >= 4) continue;
    const a = Math.random() * Math.PI * 2, r = 14 + Math.random() * 8;
    const x = Math.floor(p.location.x + Math.cos(a) * r), z = Math.floor(p.location.z + Math.sin(a) * r);
    if (!d.isChunkLoaded({ x, y: 64, z })) continue;
    const gy = U.ground(d, x, z);
    if (gy === undefined || Math.abs(gy - p.location.y) > 12) continue;
    const at = { x: x + 0.5, y: gy + 1, z: z + 0.5 };
    if (fantasyAt(d, at) !== k || nearSite(x, z, 6)) continue;
    const F = FANTASY[k];
    spawnMon(Math.random() < 0.12 ? F.strong : U.pick(F.mobs), d, at, true);
  }
}

/** ふつうの 魔物が 幻想バイオームで 出たとき、かわりに 出す 魔物（なければ undefined） */
export function fantasyReplace(k) {
  const F = FANTASY[k];
  const r = Math.random();
  if (r < 0.08) return F.strong;
  if (r < 0.55) return U.pick(F.mobs);
  return undefined;
}

// ---------------------------------------------------------------- かざり（チャンクごとに 1回だけ）
// 512×512 ブロックの 区画ごとに、32×32 チャンクぶんの「もう 見た」しるしを 16進の 文字で ためる
const marks = new Map();
const dirty = new Set();
function regionKey(cx, cz) { return `fx:${Math.floor(cx / 32)}:${Math.floor(cz / 32)}`; }
function bitsOf(key) {
  let b = marks.get(key);
  if (!b) {
    const s = U.wget(key);
    b = new Uint8Array(1024);
    if (typeof s === 'string') for (let i = 0; i < 256 && i < s.length; i++) {
      const v = parseInt(s[i], 16);
      for (let j = 0; j < 4; j++) b[i * 4 + j] = (v >> j) & 1;
    }
    marks.set(key, b);
  }
  return b;
}
function idx(cx, cz) { return (((cx % 32) + 32) % 32) * 32 + (((cz % 32) + 32) % 32); }
function seen(cx, cz) { return bitsOf(regionKey(cx, cz))[idx(cx, cz)] === 1; }
function mark(cx, cz) {
  const key = regionKey(cx, cz);
  bitsOf(key)[idx(cx, cz)] = 1;
  dirty.add(key);
}
export function saveMarks() {
  for (const key of dirty) {
    const b = marks.get(key);
    if (!b) continue;
    let s = '';
    for (let i = 0; i < 256; i++) s += ((b[i * 4] | (b[i * 4 + 1] << 1) | (b[i * 4 + 2] << 2) | (b[i * 4 + 3] << 3))).toString(16);
    U.wset(key, s);
  }
  dirty.clear();
}

function hash(a, b) {
  let h = (a * 73856093) ^ (b * 19349663) ^ 0x5bd1e995;
  h = Math.imul(h ^ (h >>> 15), 0x2c1b3c6d);
  h = Math.imul(h ^ (h >>> 12), 0x297a2d39);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
}
function weighted(list, r) {
  const total = list.reduce((s, [, w]) => s + w, 0);
  let t = r * total;
  for (const [n, w] of list) { if ((t -= w) < 0) return n; }
  return list[0][0];
}

function decorateChunk(d, cx, cz) {
  const x0 = cx * 16, z0 = cz * 16;
  const mx = x0 + 8, mz = z0 + 8;
  const gy0 = U.ground(d, mx, mz);
  if (gy0 === undefined) return true;
  const k = fantasyAt(d, { x: mx, y: gy0 + 1, z: mz });
  if (!k) return true;
  if (nearSite(mx, mz, 10)) return true;
  const F = FANTASY[k];
  // 地面の ようすを かえる（小さな まだらを いくつか）
  const patches = 2 + Math.floor(hash(cx, cz + 7) * 3);
  for (let i = 0; i < patches; i++) {
    const px = x0 + 2 + Math.floor(hash(cx + i, cz) * 12), pz = z0 + 2 + Math.floor(hash(cx, cz + i * 3) * 12);
    const r = 1 + Math.floor(hash(cx * 3 + i, cz) * 2);
    for (let x = px - r; x <= px + r; x++) for (let z = pz - r; z <= pz + r; z++) {
      if (Math.hypot(x - px, z - pz) > r + 0.3) continue;
      const gy = U.ground(d, x, z);
      if (gy === undefined) continue;
      const b = d.getBlock({ x, y: gy, z });
      if (!b || !F.ground.from.includes(b.typeId)) continue;
      try {
        b.setType(F.ground.to);
        const up = d.getBlock({ x, y: gy + 1, z });
        if (F.ground.top.length && up?.isAir && hash(x, z) < 0.35) up.setType(weighted(F.ground.top.map((t) => [t, 1]), hash(z, x)));
      } catch { }
    }
  }
  // 大きな かざり
  if (hash(cx * 5 + 1, cz * 5 - 3) > F.decoChance) return true;
  const name = weighted(F.deco, hash(cx - 11, cz + 5));
  const [sx, sy, sz] = DATA.deco[name];
  const ox = x0 + 1 + Math.floor(hash(cx, cz - 9) * (15 - sx)), oz = z0 + 1 + Math.floor(hash(cx + 9, cz) * (15 - sz));
  const cxm = ox + Math.floor(sx / 2), czm = oz + Math.floor(sz / 2);
  const gy = U.ground(d, cxm, czm);
  if (gy === undefined) return true;
  const ground = d.getBlock({ x: cxm, y: gy, z: czm });
  if (!ground || ground.isLiquid || ground.typeId.includes('water')) return true;
  // まわりの 地面が 平らで、上に 木の 幹が ない ときだけ
  for (const [x, z] of [[ox, oz], [ox + sx - 1, oz], [ox, oz + sz - 1], [ox + sx - 1, oz + sz - 1]]) {
    const g = U.ground(d, x, z);
    if (g === undefined || Math.abs(g - gy) > 2) return true;
  }
  for (let y = gy + 1; y <= gy + sy; y++) {
    const b = d.getBlock({ x: cxm, y, z: czm });
    if (b && /log|wood|stem/.test(b.typeId)) return true;
  }
  try {
    // 足もとの すきまを 土で うめてから 置く
    d.fillBlocks(new BlockVolume({ x: ox, y: gy - 2, z: oz }, { x: ox + sx - 1, y: gy, z: oz + sz - 1 }), 'minecraft:dirt',
      { blockFilter: { includeTypes: ['minecraft:air', 'minecraft:short_grass', 'minecraft:tall_grass', 'minecraft:fern'] } });
    world.structureManager.place(`tsumiki:${name}`, d, { x: ox, y: gy + 1, z: oz });
  } catch (e) { console.warn(`[幻想] かざり ${name}: ${e}`); }
  return true;
}

export function decorateTick() {
  const d = U.OW();
  let budget = 4;
  for (const p of d.getPlayers()) {
    const pcx = Math.floor(p.location.x / 16), pcz = Math.floor(p.location.z / 16);
    for (let t = 0; t < 10 && budget > 0; t++) {
      const cx = pcx + U.rand(-4, 4), cz = pcz + U.rand(-4, 4);
      if (seen(cx, cz)) continue;
      const probe = { x: cx * 16 + 8, y: Math.max(-60, Math.min(300, Math.floor(p.location.y))), z: cz * 16 + 8 };
      // まわりの チャンクも 読みこまれて いる ときだけ（かざりが はみ出さないように）
      if (!d.isChunkLoaded(probe) || !d.isChunkLoaded({ x: probe.x + 16, y: probe.y, z: probe.z + 16 }) || !d.isChunkLoaded({ x: probe.x - 16, y: probe.y, z: probe.z - 16 })) continue;
      budget--;
      if (decorateChunk(d, cx, cz)) mark(cx, cz);
    }
  }
}
