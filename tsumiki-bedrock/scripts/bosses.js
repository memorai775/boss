// ボス 7体（ゴーレム・ヴァルガ・オーガ・ゼルグ・セリシア・アンク・テンペスト）
import { world, system, EntityDamageCause, ItemStack } from '@minecraft/server';
import * as U from './util.js';
import { gain } from './player.js';
import { spawnMon, breath } from './mobs.js';
import { bossQuestDone } from './quests.js';
import { giveWhistle } from './world.js';

const ATK = EntityDamageCause.entityAttack;
const st = new Map(); // ボスid -> { t, t2 }

// 地面に 輪を えがいて、時間が きたら hit
function hazard(d, loc, col, ticks, onHit) {
  let t = 0;
  const id = system.runInterval(() => {
    t += 2;
    try {
      U.ringDust(d, col, loc, 2.1, 0.15, 16);
      if (t >= ticks) { system.clearRun(id); onHit(); }
    } catch { system.clearRun(id); }
  }, 2);
}
const players = (b, r) => U.targets(b.dimension, b.location, r);
const callCount = (b, r) => b.dimension.getEntities({ location: b.location, maxDistance: r, families: ['tk_mon'] }).length;
function summonNear(b, mon, n) {
  for (let i = 0; i < n; i++) spawnMon(mon, b.dimension, U.add(b.location, U.v3(i % 2 ? -2 : 2, 1, i - 1)));
}
function angryAt(b, hp, fn) {
  if (U.get(b, 'angry', false)) return;
  const h = U.healthOf(b);
  if (h && h.currentValue <= hp) {
    U.set(b, 'angry', true);
    U.effect(b, 'speed', 99999, 0);
    U.fxn(b.dimension, 'minecraft:villager_angry', U.add(b.location, U.v3(0, 3, 0)), 1, 1, 1, 10);
    fn();
  }
}
const say = (b, r, t) => U.msgNear(b.dimension, b.location, r, t);
function bolts(b) {
  const d = b.dimension;
  for (const p of players(b, 28)) {
    const at = { ...p.location };
    hazard(d, at, [0.2, 0.7, 1], 26, () => { try { d.spawnEntity('minecraft:lightning_bolt', at); } catch { } });
  }
  U.sound(d, 'mob.evocation_illager.prepare_attack', b.location, 1, 0.6);
}

// ---------------------------------------------------------------- ボスの 表
export const BOSSES = {
  golem: {
    name: '§5§lしじまのゴーレム', armor: 4, gear: { head: 'mossy_stone_bricks' },
    appear: '§5§l地ひびきとともに しじまのゴーレムが 目をさました！（東の方角）',
    tick(b, s) {
      const d = b.dimension;
      if (s.t === 10) { U.effect(b, 'slowness', 2, 4); say(b, 32, '§cゴーレムが こぶしを ふりあげた！ ジャンプで かわせ！'); U.sound(d, 'mob.irongolem.hit', b.location, 1, 0.5); }
      if (s.t >= 10 && s.t <= 12) for (let i = 0; i < 20; i++) U.dust(d, U.add(b.location, U.v3(Math.random() * 5.2 - 2.6, 0.2, Math.random() * 5.2 - 2.6)), 1, 0.1, 0.1);
      if (s.t >= 13) {
        s.t = 0;
        U.fx(d, 'minecraft:huge_explosion_emitter', b.location);
        U.fxn(d, 'minecraft:falling_dust_gravel_particle', U.add(b.location, U.v3(0, 0.2, 0)), 2.6, 0.1, 2.6, 40);
        U.sound(d, 'random.explode', b.location, 1, 0.6);
        for (const p of players(b, 5.5)) if (p.isOnGround) U.hurt(p, 10, b, ATK);
      }
      angryAt(b, 80, () => { U.effect(b, 'strength', 99999, 0); say(b, 48, '§c§lゴーレムの 目が 赤く 光った！ 攻撃が はげしくなる！'); });
    },
    reward(p) { const s = new ItemStack('minecraft:heart_of_the_sea', 1); s.nameTag = '§dゴーレムの核'; U.give(p, s); },
    quest: 'golem',
  },
  varga: {
    name: '§4§l空の覇者 ヴァルガ', armor: 6, title: true,
    tick(b, s) {
      const d = b.dimension;
      U.fxn(d, 'minecraft:basic_flame_particle', b.location, 3, 1, 3, 12);
      U.fxn(d, 'minecraft:basic_smoke_particle', b.location, 2.5, 1, 2.5, 3);
      if (s.t === 6) breath(b, 'dragon', 50, 40);
      s.t2++;
      if (s.t2 >= 20) {
        s.t2 = 0;
        say(b, 64, '§cヴァルガが 炎の雨を ふらせる！ 赤い輪から はなれろ！');
        U.sound(d, 'mob.enderdragon.growl', b.location, 1.5, 1.1);
        for (const p of players(b, 64)) {
          const at = { ...p.location };
          hazard(d, at, [1, 0.1, 0], 30, () => {
            U.column(d, ['minecraft:basic_flame_particle', 'minecraft:lava_particle'], at, 16, false);
            U.fx(d, 'minecraft:huge_explosion_emitter', at);
            U.sound(d, 'random.explode', at, 1, 0.8);
            for (const q of U.targets(d, at, 2.4)) { U.hurt(q, 10, U.valid(b) ? b : undefined, EntityDamageCause.fire); U.fire(q, 3); }
          });
        }
      }
      angryAt(b, 180, () => {
        spawnMon('wyvern', d, U.add(b.location, U.v3(6, 0, 0)));
        spawnMon('wyvern', d, U.add(b.location, U.v3(-6, 0, 0)));
        U.effect(b, 'speed', 99999, 1);
        say(b, 96, '§4§lヴァルガが 怒りの さけびを あげ、ひりゅうを よびよせた！');
        U.sound(d, 'mob.enderdragon.growl', b.location, 3, 0.5);
      });
      if (s.t >= 12) s.t = 0;
    },
    quest: 'varga',
  },
  ogre: {
    name: '§4§lまものの巣の主 オーガ', armor: 6, gear: { mainhand: 'golden_axe' }, title: true, flag: 'ogre', exp: 200, emer: 8,
    tick(b, s) {
      const d = b.dimension;
      U.fx(d, 'minecraft:villager_angry', U.add(b.location, U.v3(0, 4, 0)));
      if (s.t === 8) { say(b, 24, '§cオーガが オノを 大きく ふりかぶった！ はなれろ！'); U.effect(b, 'slowness', 2, 5); }
      if (s.t >= 8 && s.t <= 10) for (let i = 0; i < 25; i++) U.dust(d, U.add(b.location, U.v3(Math.random() * 6 - 3, 0.2, Math.random() * 6 - 3)), 1, 0.2, 0);
      if (s.t >= 11) {
        s.t = 0;
        U.fx(d, 'minecraft:huge_explosion_emitter', b.location);
        U.fxn(d, 'minecraft:falling_dust_gravel_particle', U.add(b.location, U.v3(0, 0.3, 0)), 3, 0.2, 3, 40);
        U.sound(d, 'random.explode', b.location, 1, 0.5);
        for (const p of players(b, 6)) { U.hurt(p, 9, b, ATK); U.effect(p, 'levitation', 1, 3); }
      }
      angryAt(b, 100, () => {
        U.effect(b, 'strength', 99999, 0);
        summonNear(b, 'goblin', 3);
        say(b, 32, '§4§lオーガが ほえ、ゴブリンの 手下を よびよせた！');
        U.sound(d, 'mob.ravager.roar', b.location, 2, 0.8);
      });
    },
  },
  zerg: {
    name: '§3§l古代王 ゼルグ', armor: 10, gear: { mainhand: 'netherite_sword', head: 'golden_helmet' }, title: true, flag: 'zerg', exp: 400, emer: 16,
    appearFx(b) { try { b.dimension.spawnEntity('minecraft:lightning_bolt', b.location); } catch { } },
    tick(b, s) {
      const d = b.dimension;
      U.fxn(d, 'minecraft:blue_flame_particle', U.add(b.location, U.v3(0, 3, 0)), 0.8, 1.4, 0.8, 4);
      U.fxn(d, 'minecraft:sculk_soul_particle', U.add(b.location, U.v3(0, 1, 0)), 1, 0.2, 1, 1);
      if (s.t === 6) breath(b, 'soul', 22, 14);
      if (s.t >= 6) s.t = 0;
      s.t2++;
      if (s.t2 >= 24) {
        s.t2 = 0;
        if (d.getEntities({ type: 'tsumiki:ghost', location: b.location, maxDistance: 32 }).length < 6) {
          summonNear(b, 'ghost', 2);
          say(b, 32, '§3ゼルグが 亡霊を よびだした！');
          U.sound(d, 'mob.evocation_illager.prepare_summon', b.location, 1, 0.6);
        }
      }
      if (U.get(b, 'angry', false) && s.t2 === 12) bolts(b);
      angryAt(b, 160, () => {
        try { d.spawnEntity('minecraft:lightning_bolt', b.location); } catch { }
        say(b, 40, '§b§lゼルグの 王冠が 光った！ いかずちが ふりそそぐ！ 青い輪から はなれろ！');
      });
    },
    onDeath(b) { for (const g of b.dimension.getEntities({ type: 'tsumiki:ghost', location: b.location, maxDistance: 48 })) g.remove(); },
    msg: ' は 古代王ゼルグを しずめた！ 都に 光が もどっていく……',
  },
  icequeen: {
    name: '§b§lこおりの女王 セリシア', armor: 8, gear: { mainhand: 'bow', head: 'diamond_helmet' }, title: true, flag: 'ice', exp: 350, emer: 12,
    tick(b, s) {
      const d = b.dimension;
      U.fxn(d, 'minecraft:snowflake_particle', U.add(b.location, U.v3(0, 2, 0)), 1, 1.5, 1, 8);
      if (s.t >= 5) { breath(b, 'ice', 22, 16); s.t = 0; }
      s.t2++;
      if (s.t2 === 16) {
        say(b, 32, '§bふぶきが ふきあれる！');
        U.sound(d, 'breeze_wind_charge.burst', b.location, 1, 0.5);
        for (const p of players(b, 20)) {
          U.fxn(d, 'minecraft:snowflake_particle', U.add(p.location, U.v3(0, 1.5, 0)), 2, 1.5, 2, 40);
          U.hurt(p, 3, b, EntityDamageCause.freezing);
          U.effect(p, 'slowness', 4, 2, true);
        }
        if (U.get(b, 'angry', false)) {
          for (const p of players(b, 24)) {
            const at = { ...p.location };
            hazard(d, at, [0.9, 0.97, 1], 26, () => {
              U.column(d, ['minecraft:snowflake_particle', 'minecraft:endrod'], at, 12, false);
              U.sound(d, 'random.glass', at, 1, 0.6);
              for (const q of U.targets(d, at, 2.2)) U.hurt(q, 8, U.valid(b) ? b : undefined, EntityDamageCause.freezing);
            });
          }
        }
      }
      if (s.t2 >= 30) {
        s.t2 = 0;
        if (callCount(b, 32) < 5) { summonNear(b, 'icesoldier', 2); summonNear(b, 'snowman', 1); say(b, 32, '§bセリシアが こおりの兵を よびだした！'); }
      }
      angryAt(b, 140, () => say(b, 40, '§b§lセリシアが 天に 手を かざした！ つららが ふってくる！ 白い輪から はなれろ！'));
    },
    reward(p) {
      const s = new ItemStack('minecraft:diamond_boots', 1);
      s.nameTag = '§bこおりのブーツ';
      U.enchant(s, { frost_walker: 2, feather_falling: 4 });
      U.give(p, s);
    },
  },
  pharaoh: {
    name: '§6§lファラオ アンク', armor: 8, gear: { mainhand: 'golden_spear', head: 'golden_helmet', chest: 'golden_chestplate' }, title: true, flag: 'phar', exp: 400, emer: 14,
    tick(b, s) {
      const d = b.dimension;
      U.fxn(d, 'minecraft:falling_dust_sand_particle', U.add(b.location, U.v3(0, 3, 0)), 1.2, 1.2, 1.2, 6);
      U.fx(d, 'minecraft:wax_particle', U.add(b.location, U.v3(0, 3, 0)));
      if (s.t >= 10) {
        s.t = 0;
        say(b, 32, '§eすなあらしが まきおこる！');
        U.sound(d, 'mob.husk.convert_to_zombie', b.location, 1, 0.5);
        for (const p of players(b, 16)) {
          U.fxn(d, 'minecraft:falling_dust_sand_particle', U.add(p.location, U.v3(0, 1.5, 0)), 2, 1.5, 2, 60);
          U.hurt(p, 4, b, ATK);
          U.effect(p, 'blindness', 3, 0, true);
        }
      }
      s.t2++;
      if (s.t2 >= 26) {
        s.t2 = 0;
        if (callCount(b, 32) < 5) {
          summonNear(b, 'mummy', 2); summonNear(b, 'scorpion', 1);
          say(b, 32, '§eひつぎが ひらき、ミイラが はいだしてきた！');
          U.sound(d, 'random.chestopen', b.location, 1, 0.5);
        }
      }
      angryAt(b, 150, () => {
        say(b, 40, '§6§lファラオの のろいが 王の間を つつむ！');
        for (const p of b.dimension.getPlayers({ location: b.location, maxDistance: 24 })) { U.effect(p, 'weakness', 20, 0, true); U.effect(p, 'hunger', 20, 1, true); }
        U.effect(b, 'resistance', 99999, 0);
        summonNear(b, 'mummy', 3);
      });
    },
    reward(p) { U.giveId(p, 'minecraft:totem_of_undying', 1); U.giveId(p, 'minecraft:gold_block', 4); },
  },
  tempest: {
    name: '§f§lかぜの王 テンペスト', armor: 8, title: true, flag: 'wind', exp: 450, emer: 16,
    tick(b, s) {
      const d = b.dimension;
      U.effect(b, 'slow_falling', 2, 0);
      U.fxn(d, 'minecraft:white_smoke_particle', U.add(b.location, U.v3(0, 2, 0)), 1.5, 1.5, 1.5, 6);
      U.fxn(d, 'minecraft:electric_spark_particle', U.add(b.location, U.v3(0, 2.5, 0)), 1, 1, 1, 4);
      if (s.t >= 8) {
        s.t = 0;
        say(b, 32, '§fたつまきが まきあがる！');
        U.sound(d, 'breeze_wind_charge.burst', b.location, 2, 0.6);
        for (const p of players(b, 12)) {
          U.fx(d, 'minecraft:breeze_wind_explosion_emitter', U.add(p.location, U.v3(0, 1, 0)));
          U.fxn(d, 'minecraft:white_smoke_particle', p.location, 0.6, 2, 0.6, 30);
          U.hurt(p, 4, b, ATK);
          U.effect(p, 'levitation', 1, 6, true);
        }
      }
      s.t2++;
      if (s.t2 >= 24) {
        s.t2 = 0;
        if (callCount(b, 32) < 4) { summonNear(b, 'windspirit', 2); say(b, 32, '§fテンペストが かぜの せいれいを よびだした！'); }
      }
      if (U.get(b, 'angry', false) && s.t2 === 12) bolts(b);
      angryAt(b, 130, () => {
        say(b, 40, '§f§lテンペストが 雷雲を よんだ！ 青い輪から はなれろ！');
        try { d.spawnEntity('minecraft:lightning_bolt', b.location); } catch { }
      });
    },
    reward(p) {
      giveWhistle(p, 'whale');
      const s = new ItemStack('minecraft:trident', 1);
      s.nameTag = '§fあらしのやり';
      U.enchant(s, { channeling: 1, loyalty: 3, impaling: 3 });
      U.give(p, s);
    },
  },
};
export const isBoss = (k) => k in BOSSES;
export const bossArmor = (k) => BOSSES[k]?.armor ?? 0;
export function bossAlive(k) {
  try { return U.OW().getEntities({ type: `tsumiki:${k}` }).length > 0; } catch { return false; }
}

export function summonBoss(k, dim, loc, force = false) {
  const B = BOSSES[k];
  if (!force && bossAlive(k)) return undefined;
  let b;
  try { b = dim.spawnEntity(`tsumiki:${k}`, loc); } catch (e) { console.warn(`[つみき] ボス ${k}: ${e}`); return undefined; }
  b.nameTag = B.name;
  if (B.gear) U.equipMob(b, B.gear);
  U.fx(dim, 'minecraft:huge_explosion_emitter', U.add(loc, U.v3(0, 1, 0)));
  U.fxn(dim, 'minecraft:endrod', U.add(loc, U.v3(0, 2, 0)), 2, 2, 2, 40);
  U.fxn(dim, 'minecraft:basic_smoke_particle', U.add(loc, U.v3(0, 2, 0)), 1.5, 2, 1.5, 40);
  U.sound(dim, k === 'varga' ? 'mob.enderdragon.growl' : 'mob.wither.spawn', loc, 1, k === 'golem' ? 0.6 : 1.1);
  B.appearFx?.(b);
  if (B.appear) U.msgNear(dim, loc, 80, B.appear);
  if (B.title || k === 'varga') U.titleNear(dim, loc, k === 'varga' ? 128 : 40, '§4§lボスせんとう', `${B.name}§r§f が あらわれた！`);
  return b;
}

export function bossTick(b, k) {
  const s = st.get(b.id) ?? { t: 0, t2: 0 };
  st.set(b.id, s);
  s.t++;
  BOSSES[k].tick(b, s);
}

export function bossDeath(b, killer) {
  const k = b.typeId.slice(8), B = BOSSES[k];
  st.delete(b.id);
  const d = b.dimension, c = b.location;
  U.fxn(d, 'minecraft:totem_particle', U.add(c, U.v3(0, 2, 0)), 2, 2, 2, 120);
  U.fxn(d, 'minecraft:sparkler_emitter', U.add(c, U.v3(0, 3, 0)), 2, 2, 2, 10);
  B.onDeath?.(b);
  const winners = d.getPlayers({ location: c, maxDistance: 48 });
  const who = killer?.typeId === 'minecraft:player' ? killer : winners[0];
  if (who) world.sendMessage(`§e${who.name}§6§l${B.msg ?? ` は ${B.name}§r§6§l を たおした！`}`);
  if (who && !winners.some((p) => p.id === who.id)) winners.push(who);
  for (const p of winners) {
    if (B.flag) U.set(p, B.flag, true);
    U.psound(p, 'random.toast', 1, 1);
  }
  if (who) {
    if (B.exp) gain(who, B.exp);
    if (B.emer) U.giveId(who, 'minecraft:emerald', B.emer);
    B.reward?.(who);
  }
  if (B.quest) bossQuestDone(B.quest);
}
