// 幻想の森（統合版。もとは つみきの勇者）: 入口。できごとと くりかえし処理を つなぐ
import { world, system, EntityInitializationCause } from '@minecraft/server';
import { fantasyPlayerTick, fantasySpawnTick, decorateTick, saveMarks } from './fantasy.js';
import * as U from './util.js';
import { DATA } from './data.js';
import { onPlayerDeath, onRespawn, touchSoul, soulTick, rememberSpot, setupKeep } from './soul.js';
import { init, apply, tick10, hudLine, guideMenu, atkBonus, armorOf, giveSpells, mpMax } from './player.js';
import { questTick, ensureElder, questMigrate } from './quests.js';
import { cast } from './spells.js';
import { onSpawn, onKill, mobTick, wyvernCheck, wildSpawnTick, noteDeath } from './mobs.js';
import { isBoss, bossArmor, bossDeath } from './bosses.js';
import { discover, visits, mapHud, spotTick, npcTalk, useWhistle, mountTick, treasureCheck } from './world.js';

// ---------------------------------------------------------------- しかけブロック
system.beforeEvents.startup.subscribe((ev) => {
  ev.blockComponentRegistry.registerCustomComponent('tsumiki:spot', {
    onTick: (e, params) => {
      const kind = /** @type {any} */ (params.params)?.kind;
      if (kind) system.run(U.safe(() => { if (e.block.isValid) spotTick(e.block, kind); }));
    },
  });
});

// ---------------------------------------------------------------- プレイヤー
world.afterEvents.playerSpawn.subscribe(U.safe((e) => {
  const p = e.player;
  if (init(p)) giveSpells(p);
  if (e.initialSpawn) ensureElder(p);
  else onRespawn(p);
  U.later(5, () => apply(p, true));
}));

world.afterEvents.itemUse.subscribe(U.safe((e) => {
  const p = e.source, id = e.itemStack.typeId;
  if (!id.startsWith('tsumiki:')) return;
  if (id.startsWith('tsumiki:sp_')) return cast(p, id.slice(11));
  if (id.startsWith('tsumiki:ride_')) return useWhistle(p, id.slice(13));
  if (id === 'tsumiki:guide') return system.run(() => guideMenu(p));
}));

world.afterEvents.itemCompleteUse.subscribe(U.safe((e) => {
  if (e.itemStack.typeId !== 'tsumiki:holy_water') return;
  holy(e.source);
}));
function holy(p) {
  U.set(p, 'mp', Math.min(mpMax(p), U.get(p, 'mp', 0) + 30));
  U.fxn(p.dimension, 'minecraft:glow_particle', U.add(p.location, U.v3(0, 1, 0)), 0.4, 0.6, 0.4, 15);
  U.psound(p, 'chime.amethyst_block', 1, 1.4);
  U.bar(p, '§b魔力が 30 回復した！');
}

world.afterEvents.playerInteractWithEntity.subscribe(U.safe((e) => {
  if (e.target.typeId === 'tsumiki:npc') system.run(() => npcTalk(e.player, e.target));
  if (e.target.typeId === 'tsumiki:soul') system.run(U.safe(() => touchSoul(e.player, e.target)));
}));
world.afterEvents.playerPlaceBlock.subscribe(U.safe((e) => {
  if (e.block.typeId === 'minecraft:crafting_table') U.set(e.player, 'bench', true);
}));
world.afterEvents.playerInteractWithBlock.subscribe(U.safe((e) => treasureCheck(e.player, e.block)));
world.beforeEvents.playerBreakBlock.subscribe((e) => {
  if (e.block.typeId !== 'minecraft:chest') return;
  const p = e.player, b = e.block;
  const fake = { typeId: b.typeId, location: { ...b.location } };
  system.run(U.safe(() => treasureCheck(p, /** @type {any} */ (fake))));
});

// ---------------------------------------------------------------- 魔物
world.afterEvents.entitySpawn.subscribe(U.safe((e) => {
  if (e.cause !== EntityInitializationCause.Spawned) return;
  const ent = e.entity;
  if (!U.valid(ent)) return;
  onSpawn(ent);
}));
world.afterEvents.entityDie.subscribe(U.safe((e) => {
  const dead = e.deadEntity, killer = e.damageSource.damagingEntity;
  noteDeath(dead);
  if (dead.typeId === 'minecraft:player') return onPlayerDeath(/** @type {any} */ (dead));
  if (dead.typeId.startsWith('tsumiki:') && isBoss(dead.typeId.slice(8))) return bossDeath(dead, killer);
  onKill(dead, killer);
}));

// 攻撃力・守りの ボーナス（レベル・役職・ボスの よろい）
world.beforeEvents.entityHurt.subscribe((e) => {
  try {
    const src = e.damageSource.damagingEntity, h = e.hurtEntity;
    if (h.typeId === 'tsumiki:npc') { e.cancel = true; return; }
    if (src?.typeId === 'minecraft:player' && e.damageSource.cause === 'entityAttack') e.damage += atkBonus(/** @type {any} */ (src));
    if (h.typeId === 'minecraft:player') {
      const a = armorOf(/** @type {any} */ (h));
      if (a) e.damage *= 1 - a * 0.04;
    } else if (h.typeId.startsWith('tsumiki:')) {
      const a = bossArmor(h.typeId.slice(8));
      if (a) e.damage *= 1 - a * 0.03;
    }
  } catch { }
});

// ---------------------------------------------------------------- くりかえし
const sleeping = new Map();
system.runInterval(U.safe(() => {
  for (const p of world.getPlayers()) {
    try {
      if (!U.get(p, 'init', false)) { if (init(p)) giveSpells(p); }
      questMigrate(p);
      tick10(p);
      questTick(p);
      mapHud(p);
      fantasyPlayerTick(p);
      rememberSpot(p);
      U.hud(p, hudLine(p));
      const s = p.isSleeping;
      if (s && !sleeping.get(p.id)) U.addv(p, 'sleeps', 1);
      sleeping.set(p.id, s);
    } catch (err) { console.warn(`[つみき] ${err}`); }
  }
  mobTick();
  soulTick();
  mountTick();
}), 10);
system.runInterval(U.safe(visits), 20);
system.runInterval(U.safe(discover), 40);
system.runInterval(U.safe(wyvernCheck), 1200);
system.runInterval(U.safe(decorateTick), 20);
system.runInterval(U.safe(fantasySpawnTick), 400);
system.runInterval(U.safe(wildSpawnTick), 100);
system.runInterval(U.safe(saveMarks), 200);

world.afterEvents.worldLoad.subscribe(() => {
  setupKeep();
  try { const o = world.scoreboard.getObjective('tk_lv'); if (o) world.scoreboard.removeObjective(o); } catch { }  // 前の 版の 横の 表示を けす
  U.msgAll(`§d[幻想の森] §f第${DATA.build}版を読み込みました。「冒険の書」で遊び方が見られます。`);
});
