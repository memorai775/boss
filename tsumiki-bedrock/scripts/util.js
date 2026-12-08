// 共通の 道具（パーティクル・音・ダメージ・アイテムの 出し入れ など）
import { world, system, MolangVariableMap, EntityDamageCause, GameMode, ItemStack, EnchantmentType } from '@minecraft/server';

export const OW = () => world.getDimension('overworld');
export const rand = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
export const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
export const v3 = (x, y, z) => ({ x, y, z });
export const add = (a, b) => ({ x: a.x + b.x, y: a.y + b.y, z: a.z + b.z });
export const mul = (a, k) => ({ x: a.x * k, y: a.y * k, z: a.z * k });
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const dist2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

export function valid(e) {
  try { return !!e && e.isValid; } catch { return false; }
}

// ---------------------------------------------------------------- しまっておく 値
/** @param {any} e @param {string} k @param {any} [d] @returns {any} */
export function get(e, k, d = 0) {
  const v = e.getDynamicProperty(k);
  return v === undefined ? d : v;
}
/** @param {any} e @param {string} k @param {any} v */
export function set(e, k, v) { e.setDynamicProperty(k, v); }
export function addv(e, k, n) { const v = get(e, k, 0) + n; e.setDynamicProperty(k, v); return v; }
/** @param {string} k @param {any} [d] @returns {any} */
export function wget(k, d = undefined) { const v = world.getDynamicProperty(k); return v === undefined ? d : v; }
export function wset(k, v) { world.setDynamicProperty(k, v); }

// ---------------------------------------------------------------- 文字・音・光
export function msg(p, t) { try { p.sendMessage(t); } catch { } }
export function msgNear(dim, loc, r, t) { for (const p of dim.getPlayers({ location: loc, maxDistance: r })) msg(p, t); }
const notes = new Map();
/** 画面下の お知らせ（2秒ほど 出る）。魔力ゲージと いっしょに hud() が 出す */
export function bar(p, t, ticks = 40) { notes.set(p.id, { t, until: system.currentTick + ticks }); }
/** 画面下（ホットバーの すぐ上）に お知らせと ゲージを まとめて 出す */
export function hud(p, gauge) {
  const n = notes.get(p.id);
  const lines = [];
  if (n && n.until > system.currentTick) lines.push(n.t); else notes.delete(p.id);
  if (gauge) lines.push(gauge);
  if (!lines.length) return;
  try { p.onScreenDisplay.setActionBar(lines.join('\n')); } catch { }
}
export function title(p, t, sub = '', stay = 60) {
  try { p.onScreenDisplay.setTitle(t, { subtitle: sub, fadeInDuration: 10, stayDuration: stay, fadeOutDuration: 20 }); } catch { }
}
export function titleNear(dim, loc, r, t, sub) { for (const p of dim.getPlayers({ location: loc, maxDistance: r })) title(p, t, sub); }
export function sound(dim, id, loc, volume = 1, pitch = 1) {
  try { dim.playSound(id, loc, { volume, pitch }); } catch { }
}
export function psound(p, id, volume = 1, pitch = 1) { try { p.playSound(id, { volume, pitch }); } catch { } }
export function fx(dim, id, loc) { try { dim.spawnParticle(id, loc); } catch { } }
export function fxn(dim, id, c, sx, sy, sz, n) {
  for (let i = 0; i < n; i++) fx(dim, id, { x: c.x + (Math.random() * 2 - 1) * sx, y: c.y + (Math.random() * 2 - 1) * sy, z: c.z + (Math.random() * 2 - 1) * sz });
}
const colorMaps = {};
export function dust(dim, loc, r, g, b) {
  const key = `${r},${g},${b}`;
  let m = colorMaps[key];
  if (!m) { m = new MolangVariableMap(); m.setColorRGB('variable.color', { red: r, green: g, blue: b }); colorMaps[key] = m; }
  try { dim.spawnParticle('minecraft:colored_flame_particle', loc, m); } catch { }
}
export function ring(dim, c, r, y, n, draw) {
  for (let k = 0; k < n; k++) {
    const a = 2 * Math.PI * k / n;
    draw({ x: c.x + r * Math.cos(a), y: c.y + y, z: c.z + r * Math.sin(a) });
  }
}
export function ringFx(dim, id, c, r, y, n) { ring(dim, c, r, y, n, (p) => fx(dim, id, p)); }
export function ringDust(dim, col, c, r, y, n) { ring(dim, c, r, y, n, (p) => dust(dim, p, col[0], col[1], col[2])); }
export function column(dim, ids, c, h, zig = true) {
  for (let k = h; k >= 0; k--) {
    const dx = zig ? ((k * 37) % 7 - 3) * 0.12 : 0;
    const dz = zig ? ((k * 53) % 7 - 3) * 0.12 : 0;
    for (const id of ids) fx(dim, id, { x: c.x + dx, y: c.y + k, z: c.z + dz });
  }
}

// ---------------------------------------------------------------- 敵と 味方
const ALIVE = [GameMode.Creative, GameMode.Spectator];
export function targets(dim, loc, r) {  // 攻撃を うける プレイヤー
  return dim.getPlayers({ location: loc, maxDistance: r, excludeGameModes: ALIVE });
}
export function enemies(dim, loc, r) {
  return dim.getEntities({ location: loc, maxDistance: r, families: ['monster'], excludeFamilies: ['tsumiki_npc'] })
    .filter((e) => e.typeId !== 'minecraft:player');
}
export function hurt(e, amount, by, cause = EntityDamageCause.magic) {
  try {
    if (by && valid(by)) e.applyDamage(amount, { cause, damagingEntity: by });
    else e.applyDamage(amount, { cause });
  } catch { }
}
export function effect(e, id, sec, amp = 0, show = false) {
  try { e.addEffect(id, Math.round(sec * 20), { amplifier: amp, showParticles: show }); } catch { }
}
export function fire(e, sec) { try { e.setOnFire(sec, true); } catch { } }
export function lift(e, power) { try { e.applyKnockback({ x: 0, z: 0 }, power); } catch { } }
export function isUndead(e) { try { return e.matches({ families: ['undead'] }); } catch { return false; } }
export function healthOf(e) { try { return e.getComponent('minecraft:health'); } catch { return undefined; } }

// ---------------------------------------------------------------- アイテム
export function inv(p) { return p.getComponent('minecraft:inventory')?.container; }
export function give(p, stack) {
  const c = inv(p);
  const left = c ? c.addItem(stack) : stack;
  if (left) p.dimension.spawnItem(left, p.location);
}
export function giveId(p, id, n = 1, name) {
  const s = new ItemStack(id, n);
  if (name) s.nameTag = name;
  give(p, s);
  return s;
}
export function count(p, test) {
  const c = inv(p);
  let n = 0;
  if (!c) return 0;
  for (let i = 0; i < c.size; i++) {
    const it = c.getItem(i);
    if (it && (typeof test === 'string' ? it.typeId === test : test(it))) n += it.amount;
  }
  return n;
}
export function take(p, id, n) {
  const c = inv(p);
  if (!c || count(p, id) < n) return false;
  for (let i = 0; i < c.size && n > 0; i++) {
    const it = c.getItem(i);
    if (!it || it.typeId !== id) continue;
    if (it.amount <= n) { n -= it.amount; c.setItem(i, undefined); }
    else { it.amount -= n; n = 0; c.setItem(i, it); }
  }
  return true;
}
export function held(p) {
  try { return inv(p)?.getItem(p.selectedSlotIndex); } catch { return undefined; }
}
export function equipped(p, slot) {
  try { return p.getComponent('minecraft:equippable')?.getEquipment(slot); } catch { return undefined; }
}
export function enchant(stack, list) {
  const en = stack.getComponent('minecraft:enchantable');
  if (!en) return stack;
  for (const [id, lv] of Object.entries(list)) {
    try { en.addEnchantment({ type: new EnchantmentType(id), level: lv }); } catch { }
  }
  return stack;
}

export function cmd(e, c) { try { e.runCommand(c); } catch { } }
export function equipMob(e, slots) {
  const map = { mainhand: 'slot.weapon.mainhand', offhand: 'slot.weapon.offhand', head: 'slot.armor.head', chest: 'slot.armor.chest', body: 'slot.armor.body', saddle: 'slot.saddle' };
  for (const [k, id] of Object.entries(slots)) cmd(e, `replaceitem entity @s ${map[k]} 0 ${id}`);
}

// ---------------------------------------------------------------- ブロック
const SOFT = /air|short_grass|tall_grass|seagrass|fern|flower|bush|vine|snow_layer|torch|sapling|tulip|dandelion|poppy|orchid|allium|azure|daisy|cornflower|lily|rose|peony|lilac|sweet_berry|carpet|button|lever|pressure_plate|rail|web|light_block|structure_void|tsumiki:sp_/;
export function passable(dim, loc) {
  try {
    const b = dim.getBlock(loc);
    if (!b) return false;
    return b.isAir || b.isLiquid || SOFT.test(b.typeId);
  } catch { return false; }
}
export function ground(dim, x, z) {  // 木や 草を のぞいた 地面の 高さ
  let b;
  try { b = dim.getTopmostBlock({ x, z }); } catch { return undefined; }
  if (!b) return undefined;
  let y = b.location.y;
  for (let i = 0; i < 40; i++) {
    const bb = dim.getBlock({ x, y, z });
    if (!bb) return undefined;
    if (bb.isAir || /leaves|log|wood|vine|short_grass|tall_grass|seagrass|fern|flower|bush|mushroom|bamboo|sugar_cane|cactus|snow_layer|tulip|poppy|dandelion|azalea|moss_carpet|pumpkin|melon/.test(bb.typeId)) { y--; continue; }
    return y;
  }
  return y;
}

export function later(ticks, fn) { return system.runTimeout(() => { try { fn(); } catch (e) { console.warn(`[つみき] ${e}`); } }, ticks); }
export function safe(fn) { return (...a) => { try { return fn(...a); } catch (e) { console.warn(`[つみき] ${e}\n${e?.stack ?? ''}`); } }; }
