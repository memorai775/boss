// 共通の 道具（パーティクル・音・ダメージ・アイテムの 出し入れ など）
import { world, system, MolangVariableMap, EntityDamageCause, GameMode, ItemStack, EnchantmentType } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';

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
// お知らせは チャットにも 画面の まんなかにも 出さず、左がわに 小さく 出す（最大 4行・4秒ほど）。
// 魔力ゲージも 同じ タイトルの 文字で 送る：先頭 12文字が ゲージの 値、のこりが お知らせ。
// 画面の 位置・大きさ・ゲージの 絵は リソースパックの ui/hud_screen.json で 決めている
const notes = new Map();
const shown = new Map();
const heads = new Map();
function plain(t) { return String(t).replace(/§l/g, ''); }
/** 小さな お知らせ */
export function note(p, t, ticks = 80) {
  if (!t) return;
  const list = (notes.get(p.id) ?? []).filter((n) => n.until > system.currentTick && n.t !== plain(t));
  list.push({ t: plain(t), until: system.currentTick + ticks });
  while (list.length > 4) list.shift();
  notes.set(p.id, list);
  showNotes(p);
}
function showNotes(p, force = false) {
  const list = notes.get(p.id) ?? [];
  const text = (heads.get(p.id) ?? 'tk--' + ' '.repeat(8)) + list.map((n) => n.t).join('\n');
  if (!force && shown.get(p.id) === text) return;
  shown.set(p.id, text);
  try { p.onScreenDisplay.setTitle(text, { fadeInDuration: 0, stayDuration: 100, fadeOutDuration: 0 }); } catch { }
}
export const msg = note;
export const bar = note;
export function msgNear(dim, loc, r, t) { for (const p of dim.getPlayers({ location: loc, maxDistance: r })) note(p, t); }
export function msgAll(t) { for (const p of world.getPlayers()) note(p, t); }
export function title(p, t, sub = '', _stay = 0) { note(p, sub ? `${t} §r§7${sub}` : t, 100); }
export function titleNear(dim, loc, r, t, sub) { for (const p of dim.getPlayers({ location: loc, maxDistance: r })) title(p, t, sub); }
/** 10tickごと：魔力ゲージの 値（12文字）を 送る。ついでに 古い お知らせを けす */
export function hud(p, head) {
  const list = (notes.get(p.id) ?? []).filter((n) => n.until > system.currentTick);
  notes.set(p.id, list);
  heads.set(p.id, head);
  showNotes(p, system.currentTick % 40 < 10);
}

// 会話（村長などの せりふ）は 小さな 画面で まとめて 見せる。つづけて 開くと ぶつかるので 順番に
const talk = new Map();
const chain = new Map();
/** 画面を 順番に 出す */
export function queueForm(p, open) {
  const prev = chain.get(p.id) ?? Promise.resolve();
  const next = prev.then(() => open()).catch(() => undefined);
  chain.set(p.id, next);
  return next;
}
/** @returns {Promise<any>} */
export function showForm(p, f) { return queueForm(p, () => f.show(p)); }
/** せりふを ためる。flushTalk で 1つの 画面に して 出す（よばなければ つぎの 処理で 自動で 出る） */
export function say(p, who, lines) {
  let t = talk.get(p.id);
  if (!t) {
    t = { who, lines: [] };
    talk.set(p.id, t);
    system.run(() => flushTalk(p));
  }
  t.lines.push(...lines);
}
export function flushTalk(p) {
  const t = talk.get(p.id);
  if (!t) return Promise.resolve();
  talk.delete(p.id);
  return queueForm(p, () => new ActionFormData().title(t.who).body(t.lines.join('\n\n')).button('閉じる').show(p));
}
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
/** 魔法陣を 1つ 出す。dir は 円が 向く 方向、col は [赤, 緑, 青]（0〜1）、kind は 模様（0〜2） */
export function magicCircle(dim, at, dir, size, col, kind = 0, life = 1.4, spin = 80) {
  const m = new MolangVariableMap();
  m.setColorRGB('variable.color', { red: col[0], green: col[1], blue: col[2] });
  m.setFloat('variable.dir_x', dir.x); m.setFloat('variable.dir_y', dir.y); m.setFloat('variable.dir_z', dir.z);
  m.setFloat('variable.size', size); m.setFloat('variable.kind', kind);
  m.setFloat('variable.life', life); m.setFloat('variable.spin', spin);
  try { dim.spawnParticle('tsumiki:magic_circle', at, m); } catch { }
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
    // プレイヤー同士は 世界の「仲間を攻撃」の 設定に 左右されないよう、攻撃した 人を つけずに 当てる
    if (by && valid(by) && !(e.typeId === 'minecraft:player' && by.typeId === 'minecraft:player')) e.applyDamage(amount, { cause, damagingEntity: by });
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
