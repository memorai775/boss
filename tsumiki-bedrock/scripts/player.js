// レベル・けいけんち・MP・役職
import { world, ItemStack, EquipmentSlot } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import { DATA } from './data.js';
import * as U from './util.js';
import { questName, questProgress, showQuest, callElder } from './quests.js';

export const MAX_LV = 50;
export const JOBS = {
  1: { name: '戦士', c: '§c', mp: 30, hp: 6, atk: 2, armor: 3, icon: 'textures/items/tsumiki/sp_spin',
    text: '体力と攻撃力と守りが高い。技：回転斬り・雄叫び・大地割り' },
  2: { name: '魔法使い', c: '§d', mp: 50, hp: -2, icon: 'textures/items/tsumiki/sp_fire',
    text: '体は弱いが強力な攻撃魔法。魔法：炎の矢・雷の槍・流星群' },
  3: { name: '僧侶', c: '§b', mp: 45, hp: 2, armor: 1, icon: 'textures/items/tsumiki/sp_heal',
    text: '仲間を癒し守る。魔法：癒しの光・守りの祈り・光の柱' },
  4: { name: '狩人', c: '§a', mp: 35, speed: true, icon: 'textures/items/tsumiki/sp_pierce',
    text: '素早く遠くを狙う。技：貫きの矢・風のステップ・矢の雨' },
  5: { name: '魔物使い', c: '§2', mp: 40, hp: 2, icon: 'textures/items/tsumiki/sp_wolves',
    text: '獣を呼び仲間にして戦う。技：狼呼び・ゴーレム呼び・獣の大行進' },
  6: { name: '盗賊', c: '§7', mp: 35, speed: true, icon: 'textures/items/tsumiki/sp_steal',
    text: '影から素早く襲う。技：影縫い・姿消し・盗む' },
  7: { name: '竜騎士', c: '§4', mp: 40, hp: 4, atk: 1, armor: 2, icon: 'textures/items/tsumiki/sp_dbreath',
    text: '竜の力を宿した騎士。技：竜の息吹・ドラゴンダイブ・炎の竜巻' },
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
  U.msg(p, '§d[幻想の森] §f近くの村長ポルカに話し掛けよう！（スマホは「話す」ボタン）');
  U.msg(p, '§7「冒険の書」を使うと強さ・役職・遊び方が見られます。');
  return true;
}

export function gain(p, n) {
  if (n <= 0) return;
  U.addv(p, 'exp', n);
  U.bar(p, `§a+${n}経験値`);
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
  U.title(p, '§6§lレベルアップ！', `レベル ${l}に上がった！`, 40);
  U.psound(p, 'random.levelup', 1, 1.2);
  U.fxn(p.dimension, 'minecraft:totem_particle', U.add(p.location, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 30);
  for (const s of DATA.spells) {
    if (s.job === job(p) && s.lv === l && s.lv > 1) {
      giveSpell(p, s);
      U.msg(p, `§6新しい技「§l${s.name}§r§6」を覚えた！`);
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
  it.setLore([`§7${JOBS[s.job].name}の技・魔力 ${s.mp}`, '§8手に持って使うと発動']);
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
  U.msgAll(`§e${p.name}§fは ${J.c}§l${J.name}§r§fになった！`);
  U.msg(p, `§7${J.text}`);
  const c = U.add(p.location, U.v3(0, 1, 0));
  U.fxn(p.dimension, 'minecraft:totem_particle', c, 0.5, 1, 0.5, 50);
  U.fxn(p.dimension, 'minecraft:endrod', c, 0.3, 1.2, 0.3, 30);
  U.psound(p, 'beacon.power', 1, 1.2);
  U.psound(p, 'random.levelup', 1, 0.8);
}

export async function jobMenu(p, first = false) {
  const f = new ActionFormData().title('§6§l役職を選ぶ')
    .body(`村長ポルカ「おぬしはどの道を行く？役職は後からでも変えられるぞ。」\n\n${Object.values(JOBS).map((J) => `${J.c}§l${J.name}§r　${J.text}`).join('\n')}`);
  const ids = Object.keys(JOBS).map(Number);
  for (const n of ids) f.button(`${JOBS[n].c}§l${JOBS[n].name}`, JOBS[n].icon);
  const r = await U.showForm(p, f);
  if (!r || r.canceled || r.selection === undefined) {
    if (first) U.msg(p, '§7（役職は後で村長か教会、または「冒険の書」から選べます）');
    return;
  }
  chooseJob(p, ids[r.selection]);
}

// ---------------------------------------------------------------- つよさ・あそびかた
export function statusText(p) {
  const l = lv(p);
  const J = JOBS[job(p)];
  return [
    `§7名前　§f${p.name}`,
    `§7レベル　§f${l}${l >= MAX_LV ? '（最大）' : ''}`,
    `§7経験値　§f${U.get(p, 'exp', 0)} / ${need(l)}`,
    `§7レベルボーナス　§f最大体力 +${l - 1}・攻撃力 +${((l - 1) * 0.2).toFixed(1)}`,
    `§7役職　${J ? `${J.c}§l${J.name}` : '§fまだない（村長に話し掛けよう）'}`,
    `§7魔力　§b${U.get(p, 'mp', 0)}§f / ${mpMax(p)}`,
    `§7クエスト　§e${questName(p)}`,
    questProgress(p),
  ].filter(Boolean).join('\n');
}

export const HELP = [
  '§d【幻想の森の遊び方】',
  '§b・村長ポルカに話し掛けるとクエストがもらえる。達成したら報告するとご褒美と経験値',
  '§b・レベルは画面下の緑の経験値バー、魔力はその上の青いゲージで見られる',
  '§b・魔物を倒すと経験値。レベルが上がると最大体力と攻撃力が上がる（最大レベル50）',
  '§b・役職を選ぶと技のアイテムがもらえる。手に持って使うと発動。レベル5 と 12 で新しい技',
  '§b・魔力は時間で回復。道具屋の「魔法の聖水」でも回復',
  '§b・夜空には炎の飛竜、地上には光る強敵やゴブリン・骨の騎士・雷ボムなどが現れる',
  '§d・森や沼の一部は幻想の世界に変わっている。妖精の森（普通の森）・魔の森（暗い森）・白銀の森（シラカバの森）・毒の沼（沼）では、色も空も違い、その土地だけの魔物が住んでいる',
  '§b・まれに光る「金色ぷるキューブ」がいる。倒すと大量の経験値！',
  '§b・世界には交易の町・魔物の巣・古代都市・宝のありか・氷の城・大ピラミッド・天空の塔がある。地図は村長や町の地図屋から',
  '§b・地図を手に持つと目的地の方角と距離が画面に出る',
  '§b・町の牧場主から「呼び笛」を買うと乗り物を呼べる（馬・らくだ・骨の馬・ノーチラス・空飛ぶ空くじら）',
].join('\n');

export async function guideMenu(p) {
  const f = new ActionFormData().title('§6§l冒険の書').body(statusText(p))
    .button('§l役職を選ぶ／変える', 'textures/items/totem')
    .button('§l遊び方', 'textures/items/book_normal')
    .button('§l今のクエスト', 'textures/items/map_filled')
    .button('§l村長をここに呼ぶ', 'textures/items/emerald');
  const r = await U.showForm(p, f);
  if (!r || r.canceled) return;
  if (r.selection === 0) return jobMenu(p);
  if (r.selection === 1) return U.showForm(p, new ActionFormData().title('§6§l遊び方').body(HELP).button('閉じる'));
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
/** 魔力ゲージに 送る 12文字：tk・量(00〜20 / 役職なしは --)・レベル(2)・魔力(3)・最大魔力(3) */
export function hudLine(p) {
  const L = Math.min(99, lv(p));
  const mm = Math.min(999, mpMax(p)), mp = Math.min(mm, U.get(p, 'mp', 0));
  const n = job(p) ? String(Math.round((mp / Math.max(1, mm)) * 20)).padStart(2, '0') : '--';
  return `tk${n}${String(L).padStart(2, ' ')}${String(mp).padStart(3, ' ')}${String(mm).padStart(3, ' ')}`;
}

export function hasGoodArmor(p) {
  const ok = /^minecraft:(iron|diamond|netherite)_chestplate$/;
  const ch = U.equipped(p, EquipmentSlot.Chest);
  return (ch && ok.test(ch.typeId)) || U.count(p, (it) => ok.test(it.typeId)) > 0;
}
