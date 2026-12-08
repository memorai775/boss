// 魂：死んだ 場所に 持ち物を あずかった 魂が 浮かぶ。本人が タップすると ぜんぶ もどる
import { world, EquipmentSlot } from '@minecraft/server';
import * as U from './util.js';

const KEEP = /^tsumiki:(sp_|guide)/;  // 魔法と 冒険の書は 手もとに 残す
const SLOTS = [EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet, EquipmentSlot.Offhand];
const safeSpot = new Map();

/** 10tickごと：足もとが しっかりした 場所を おぼえておく（奈落や 溶岩で 死んだとき 用） */
export function rememberSpot(p) {
  try {
    if (!p.isOnGround || p.isInWater) return;
    const b = p.dimension.getBlock(p.location);
    if (b && /lava/.test(b.typeId)) return;
    safeSpot.set(p.id, { dim: p.dimension.id, loc: { ...p.location } });
  } catch { }
}

export function setupKeep() {
  try { world.getDimension('overworld').runCommand('gamerule keepinventory true'); } catch { }
}

/** 死んだとき */
export function onPlayerDeath(p) {
  const d = p.dimension;
  let loc = { ...p.location };
  let bad = loc.y < d.heightRange.min + 1;
  try { bad ||= /lava/.test(d.getBlock(loc)?.typeId ?? ''); } catch { }
  if (bad) {
    const s = safeSpot.get(p.id);
    if (!s || s.dim !== d.id) return;  // 置く 場所が ない ときは 持ち物を そのまま 持たせておく
    loc = s.loc;
  }
  const items = [];
  const inv = U.inv(p);
  if (inv) for (let i = 0; i < inv.size; i++) {
    const it = inv.getItem(i);
    if (it && !KEEP.test(it.typeId)) items.push(['i', i, it]);
  }
  const eq = p.getComponent('minecraft:equippable');
  if (eq) for (const sl of SLOTS) {
    const it = eq.getEquipment(sl);
    if (it) items.push(['e', sl, it]);
  }
  if (!items.length) return;
  let soul;
  try { soul = d.spawnEntity('tsumiki:soul', { x: loc.x, y: loc.y + 0.6, z: loc.z }); } catch { return; }
  const box = soul.getComponent('minecraft:inventory')?.container;
  if (!box) { soul.remove(); return; }
  let n = 0;
  for (const [kind, slot, it] of items) {
    if (n >= box.size) break;
    box.setItem(n++, it);
    if (kind === 'i') inv.setItem(/** @type {number} */ (slot), undefined);
    else eq.setEquipment(/** @type {any} */ (slot), undefined);
  }
  soul.nameTag = `§b${p.name}の魂\n§7タップで持ち物を回収`;
  soul.setDynamicProperty('owner', p.id);
  soul.setDynamicProperty('ownerName', p.name);
  U.set(p, 'soulPos', JSON.stringify({ dim: d.id, x: Math.floor(loc.x), y: Math.floor(loc.y), z: Math.floor(loc.z) }));
}

/** 生きかえったとき：魂の 場所を 知らせる */
export function onRespawn(p) {
  const s = U.get(p, 'soulPos', '');
  if (!s) return;
  const q = JSON.parse(s);
  U.note(p, `§b魂が死んだ場所に浮かんでいます（${q.x}, ${q.y}, ${q.z}）`, 200);
}

/** タップしたとき */
export function touchSoul(p, soul) {
  const owner = soul.getDynamicProperty('owner');
  if (owner && owner !== p.id) {
    U.note(p, `§7これは ${soul.getDynamicProperty('ownerName')}の魂です`);
    return;
  }
  const box = soul.getComponent('minecraft:inventory')?.container;
  const eq = p.getComponent('minecraft:equippable');
  const armorSlot = (id) => (/_helmet$|turtle_helmet|carved_pumpkin/.test(id) ? EquipmentSlot.Head
    : /_chestplate$|^minecraft:elytra$/.test(id) ? EquipmentSlot.Chest
      : /_leggings$/.test(id) ? EquipmentSlot.Legs
        : /_boots$/.test(id) ? EquipmentSlot.Feet
          : /^minecraft:(shield|totem_of_undying)$/.test(id) ? EquipmentSlot.Offhand : undefined);
  if (box) for (let i = 0; i < box.size; i++) {
    const it = box.getItem(i);
    if (!it) continue;
    const sl = armorSlot(it.typeId);
    if (sl && eq && !eq.getEquipment(sl)) eq.setEquipment(sl, it);
    else U.give(p, it);
    box.setItem(i, undefined);
  }
  const d = soul.dimension, c = soul.location;
  U.fxn(d, 'minecraft:soul_particle', c, 0.5, 0.8, 0.5, 20);
  U.fxn(d, 'minecraft:totem_particle', c, 0.4, 0.6, 0.4, 20);
  U.sound(d, 'random.orb', c, 1, 0.8);
  soul.remove();
  U.set(p, 'soulPos', '');
  U.note(p, '§b持ち物を取り戻した！');
}

/** 10tickごと：魂の まわりに 青い 光 */
export function soulTick() {
  const d0 = new Set();
  for (const p of world.getPlayers()) {
    let list = [];
    try { list = p.dimension.getEntities({ type: 'tsumiki:soul', location: p.location, maxDistance: 48 }); } catch { }
    for (const s of list) {
      if (d0.has(s.id)) continue;
      d0.add(s.id);
      const c = s.location;
      U.fx(s.dimension, 'minecraft:soul_particle', { x: c.x + Math.random() - 0.5, y: c.y + 0.5 + Math.random(), z: c.z + Math.random() - 0.5 });
      U.dust(s.dimension, { x: c.x, y: c.y + 1.6, z: c.z }, 0.6, 0.95, 1);
    }
  }
}
