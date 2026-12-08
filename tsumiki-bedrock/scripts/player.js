// レベル・けいけんち・MP・役職
import { world, ItemStack, EquipmentSlot } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import { DATA } from './data.js';
import * as U from './util.js';
import { questName, questProgress, showQuest, callElder } from './quests.js';

export const MAX_LV = 50;
export const JOBS = {
  1: { name: 'せんし', c: '§c', mp: 30, hp: 6, atk: 2, armor: 3, icon: 'textures/items/tsumiki/sp_spin',
    text: '体力と 攻撃力と 守りが 高い。わざ：かいてん斬り・おたけび・だいちわり' },
  2: { name: 'まほうつかい', c: '§d', mp: 50, hp: -2, icon: 'textures/items/tsumiki/sp_fire',
    text: '体は よわいが 強力な 攻撃まほう。まほう：ほのおの矢・いかずちの槍・りゅうせいぐん' },
  3: { name: 'そうりょ', c: '§b', mp: 45, hp: 2, armor: 1, icon: 'textures/items/tsumiki/sp_heal',
    text: '仲間を いやし 守る。まほう：いやしの光・まもりの祈り・ひかりの柱' },
  4: { name: 'かりゅうど', c: '§a', mp: 35, speed: true, icon: 'textures/items/tsumiki/sp_pierce',
    text: 'すばやく 遠くを ねらう。わざ：つらぬきの矢・かぜのステップ・やのあめ' },
  5: { name: 'まものつかい', c: '§2', mp: 40, hp: 2, icon: 'textures/items/tsumiki/sp_wolves',
    text: 'けものを よび 仲間に して たたかう。わざ：おおかみよび・ゴーレムよび・けものの大行進' },
  6: { name: 'とうぞく', c: '§7', mp: 35, speed: true, icon: 'textures/items/tsumiki/sp_steal',
    text: 'かげから すばやく おそう。わざ：かげぬい・すがたけし・ぬすむ' },
  7: { name: 'りゅうきし', c: '§4', mp: 40, hp: 4, atk: 1, armor: 2, icon: 'textures/items/tsumiki/sp_dbreath',
    text: '竜の 力を やどした 騎士。わざ：りゅうのいぶき・ドラゴンダイブ・ほのおのたつまき' },
};

export const lv = (p) => U.get(p, 'lv', 1);
export const job = (p) => U.get(p, 'job', 0);
export const need = (l) => 4 * l * l + 6 * l;
export const mpMax = (p) => (job(p) ? JOBS[job(p)].mp + lv(p) * 2 : 0);
export const atkBonus = (p) => (lv(p) - 1) * 0.2 + (JOBS[job(p)]?.atk ?? 0);
export const armorOf = (p) => JOBS[job(p)]?.armor ?? 0;

export function init(p) {
  if (U.get(p, 'init', false)) return false;
  for (const [k, v] of Object.entries({ init: true, lv: 1, exp: 0, job: 0, mp: 0, cd: 0, q: 0, ready: false, intro: false,
    base: 0, kills: 0, sleeps: 0, bench: false, town: false, dig: false, ogre: false, zerg: false, ice: false, phar: false, wind: false })) U.set(p, k, v);
  const book = new ItemStack('tsumiki:guide', 1);
  U.give(p, book);
  U.msg(p, '§d[幻想の森] §f近くの 村長ポルカに 話しかけよう！（スマホは「はなす」ボタン）');
  U.msg(p, '§7「ぼうけんのしょ」を 使うと つよさ・役職・あそびかたが 見られます。');
  return true;
}

export function gain(p, n) {
  if (n <= 0) return;
  U.addv(p, 'exp', n);
  U.bar(p, `§a+${n} けいけんち`);
  U.psound(p, 'random.orb', 0.4, 1.4);
  checkLevel(p);
}

function checkLevel(p) {
  for (let i = 0; i < 60; i++) {
    const l = lv(p);
    if (l >= MAX_LV) return;
    const e = U.get(p, 'exp', 0);
    if (e < need(l)) return;
    U.set(p, 'exp', e - need(l));
    U.set(p, 'lv', l + 1);
    levelUp(p, l + 1);
  }
}

function levelUp(p, l) {
  apply(p, true);
  U.healthOf(p)?.resetToMaxValue();
  U.title(p, '§6§lレベルアップ！', `レベル ${l} に 上がった！`, 40);
  U.psound(p, 'random.levelup', 1, 1.2);
  U.fxn(p.dimension, 'minecraft:totem_particle', U.add(p.location, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 30);
  for (const s of DATA.spells) {
    if (s.job === job(p) && s.lv === l && s.lv > 1) {
      giveSpell(p, s);
      U.msg(p, `§6★ あたらしい わざ「§l${s.name}§r§6」を おぼえた！`);
    }
  }
}

// HP・速さ（効果で つける。死んだり 牛乳を のんだりしても すぐ もどす）
export function apply(p, force = false) {
  const boost = (lv(p) - 1) + (JOBS[job(p)]?.hp ?? 0);
  const amp = Math.floor(boost / 4) - 1;
  const cur = p.getEffect('health_boost');
  if (amp >= 0 && (force || !cur || cur.amplifier !== amp || cur.duration < 200)) {
    if (cur && cur.amplifier !== amp) p.removeEffect('health_boost');
    U.effect(p, 'health_boost', 99999, amp);
  } else if (amp < 0 && cur) {
    p.removeEffect('health_boost');
  }
  if (JOBS[job(p)]?.speed) {
    const sp = p.getEffect('speed');
    if (!sp || sp.duration < 60) U.effect(p, 'speed', 6, 0);
  }
  const mm = mpMax(p);
  if (U.get(p, 'mp', 0) > mm) U.set(p, 'mp', mm);
}

// ---------------------------------------------------------------- わざの アイテム
function spellItem(s) {
  const it = new ItemStack(`tsumiki:sp_${s.id}`, 1);
  it.setLore([`§7${JOBS[s.job].name}の わざ ・ 魔力 ${s.mp}`, '§8手に持って 使うと 発動']);
  return it;
}
function hasItem(p, id) { return U.count(p, id) > 0; }
export function giveSpell(p, s) { if (!hasItem(p, `tsumiki:sp_${s.id}`)) U.give(p, spellItem(s)); }
export function giveSpells(p) {
  for (const s of DATA.spells) if (s.job === job(p) && lv(p) >= s.lv) giveSpell(p, s);
}
function clearSpells(p) {
  const c = U.inv(p);
  if (!c) return;
  for (let i = 0; i < c.size; i++) {
    const it = c.getItem(i);
    if (it && it.typeId.startsWith('tsumiki:sp_')) c.setItem(i, undefined);
  }
}

export function chooseJob(p, n) {
  if (!JOBS[n] || job(p) === n) return;
  const J = JOBS[n];
  U.set(p, 'job', n);
  clearSpells(p);
  if (!J.speed) p.removeEffect('speed');
  apply(p, true);
  giveSpells(p);
  U.set(p, 'mp', mpMax(p));
  U.title(p, `${J.c}§l${J.name}`, J.text.split('。')[0], 50);
  world.sendMessage(`§e${p.name}§f は ${J.c}§l${J.name}§r§f に なった！`);
  U.msg(p, `§7${J.text}`);
  const c = U.add(p.location, U.v3(0, 1, 0));
  U.fxn(p.dimension, 'minecraft:totem_particle', c, 0.5, 1, 0.5, 50);
  U.fxn(p.dimension, 'minecraft:endrod', c, 0.3, 1.2, 0.3, 30);
  U.psound(p, 'beacon.power', 1, 1.2);
  U.psound(p, 'random.levelup', 1, 0.8);
}

export async function jobMenu(p, first = false) {
  const f = new ActionFormData().title('§6§l役職を えらぶ')
    .body(`村長ポルカ「おぬしは どの道を ゆく？ 役職は あとからでも かえられるぞ。」\n\n${Object.values(JOBS).map((J) => `${J.c}§l${J.name}§r　${J.text}`).join('\n')}`);
  const ids = Object.keys(JOBS).map(Number);
  for (const n of ids) f.button(`${JOBS[n].c}§l${JOBS[n].name}`, JOBS[n].icon);
  const r = await f.show(p);
  if (r.canceled || r.selection === undefined) {
    if (first) U.msg(p, '§7（役職は あとで 村長か 教会、または「ぼうけんのしょ」から えらべます）');
    return;
  }
  chooseJob(p, ids[r.selection]);
}

// ---------------------------------------------------------------- つよさ・あそびかた
export function statusText(p) {
  const l = lv(p);
  const J = JOBS[job(p)];
  return [
    `§7なまえ　§f${p.name}`,
    `§7レベル　§f${l}${l >= MAX_LV ? '（さいだい）' : ''}`,
    `§7けいけんち　§f${U.get(p, 'exp', 0)} / ${need(l)}`,
    `§7レベルボーナス　§f最大体力 +${l - 1}・攻撃力 +${((l - 1) * 0.2).toFixed(1)}`,
    `§7役職　${J ? `${J.c}§l${J.name}` : '§fまだ ない（村長に 話しかけよう）'}`,
    `§7魔力　§b${U.get(p, 'mp', 0)}§f / ${mpMax(p)}`,
    `§7クエスト　§e${questName(p)}`,
    questProgress(p),
  ].filter(Boolean).join('\n');
}

export const HELP = [
  '§d━━ 幻想の森 あそびかた ━━',
  '§b・村長ポルカに 話しかけると クエストが もらえる。達成したら 報告すると ごほうびと けいけんち',
  '§b・レベルは 画面下の 緑の けいけんちバー、魔力は その上の 青い ゲージで 見られる',
  '§b・魔物を たおすと けいけんち。レベルが 上がると 最大体力と 攻撃力が 上がる（さいだい レベル50）',
  '§b・役職を えらぶと わざの アイテムが もらえる。手に持って 使うと 発動。レベル5 と 12 で あたらしい わざ',
  '§b・魔力は 時間で 回復。道具屋の「まほうのせいすい」でも 回復',
  '§b・夜空には 炎の ひりゅう、地上には 光る 強敵や ゴブリン・ほねの騎士・いかずちボム などが あらわれる',
  '§d・森や 沼の 一部は 幻想の 世界に かわっている。妖精の森（ふつうの森）・魔の森（暗い森）・白銀の森（シラカバの森）・毒の沼（沼）では、色も 空も ちがい、その 土地だけの 魔物が すんでいる',
  '§b・まれに 光る「きんいろぷるキューブ」が いる。たおすと 大量の けいけんち！',
  '§b・世界には 交易の町・まものの巣・古代都市・宝のありか・こおりの城・大ピラミッド・てんくうの塔 が ある。地図は 村長や 町の地図屋から',
  '§b・地図を 手に持つと 目的地の 方角と きょりが 画面に 出る',
  '§b・町の 牧場主から「よびぶえ」を 買うと 乗り物を よべる（うま・らくだ・ほねのうま・ノーチラス・空とぶ そらくじら）',
].join('\n');

export async function guideMenu(p) {
  const f = new ActionFormData().title('§6§lぼうけんのしょ').body(statusText(p))
    .button('§l役職を えらぶ／かえる', 'textures/items/totem')
    .button('§lあそびかた', 'textures/items/book_normal')
    .button('§lいまの クエスト', 'textures/items/map_filled')
    .button('§l村長を ここに よぶ', 'textures/items/emerald');
  const r = await f.show(p);
  if (r.canceled) return;
  if (r.selection === 0) return jobMenu(p);
  if (r.selection === 1) return new ActionFormData().title('§6§lあそびかた').body(HELP).button('とじる').show(p);
  if (r.selection === 2) return showQuest(p);
  if (r.selection === 3) return callElder(p);
}

// ---------------------------------------------------------------- 10tick ごとの 処理
// レベルと けいけんちは 画面下の 緑の けいけんちバー（数字が レベル）に 出す
function syncXp(p) {
  try {
    const L = lv(p);
    const frac = L >= MAX_LV ? 0 : Math.min(0.99, U.get(p, 'exp', 0) / need(L));
    const now = p.totalXpNeededForNextLevel ? p.xpEarnedAtCurrentLevel / p.totalXpNeededForNextLevel : 0;
    if (p.level === L && Math.abs(now - frac) < 0.02) return;
    p.resetLevel();
    p.addLevels(L);
    p.addExperience(Math.floor(frac * p.totalXpNeededForNextLevel));
  } catch { }
}

export function tick10(p) {
  apply(p);
  const j = job(p);
  if (j) {
    const mm = mpMax(p);
    const mp = U.get(p, 'mp', 0);
    if (mp < mm) U.set(p, 'mp', Math.min(mm, mp + (j === 2 || j === 3 ? 2 : 1)));
  }
  syncXp(p);
}

/** 画面下（ホットバーの 上）に 出す 1行：レベル と 魔力ゲージ */
export function hudLine(p) {
  const L = lv(p);
  let t = `§6§lレベル ${L}§r`;
  if (job(p)) {
    const mm = mpMax(p), mp = U.get(p, 'mp', 0);
    const n = Math.round((mp / Math.max(1, mm)) * 20);
    t += `   §b魔力 §3[§b${'|'.repeat(n)}§8${'|'.repeat(20 - n)}§3] §f${mp}/${mm}`;
  }
  return t;
}

export function hasGoodArmor(p) {
  const ok = /^minecraft:(iron|diamond|netherite)_chestplate$/;
  const ch = U.equipped(p, EquipmentSlot.Chest);
  return (ch && ok.test(ch.typeId)) || U.count(p, (it) => ok.test(it.typeId)) > 0;
}
