// 村長ポルカと クエスト
import { world, ItemStack, Potions, EquipmentSlot } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import * as U from './util.js';
import { gain, jobMenu } from './player.js';
import { giveMap, giveWhistle } from './world.js';
import { summonBoss, bossAlive } from './bosses.js';

const ELDER = '§6【村長ポルカ】§f';
export function elderSay(p, ...lines) { for (const t of lines) U.msg(p, ELDER + t); }

export function herb(n = 1, strong = false) {
  let s;
  try { s = Potions.resolve(strong ? 'minecraft:strong_healing' : 'minecraft:healing', 'Consume'); } catch { s = new ItemStack('minecraft:potion', 1); }
  s.amount = n;
  s.nameTag = strong ? '§aじょうやくそう' : '§aやくそう';
  return s;
}
function named(id, name, lore, ench) {
  const s = new ItemStack(id, 1);
  s.nameTag = name;
  if (lore) s.setLore(lore);
  if (ench) U.enchant(s, ench);
  return s;
}

const LOG = /_log$|_wood$|_stem$|_hyphae$/;
const WEAPON = /_sword$|_axe$|_spear$|^minecraft:mace$|^minecraft:trident$/;
const GOODSWORD = /^minecraft:(iron|diamond|netherite)_sword$/;
const LIGHT = /torch|lantern|glowstone|sea_lantern|shroomlight|campfire|lit_pumpkin|end_rod|lit_redstone_lamp|candle|froglight/;
const offhand = (p) => U.equipped(p, EquipmentSlot.Offhand);

function indoors(p) {
  const d = p.dimension, l = p.location;
  for (let y = 2; y < 24; y++) {
    const b = d.getBlock({ x: l.x, y: l.y + y, z: l.z });
    if (!b) return false;
    if (!b.isAir) return true;
  }
  return false;
}
function near(p, re) {
  const d = p.dimension, l = p.location;
  for (const dy of [0, 1, -1, 2]) for (let dx = -4; dx <= 4; dx++) for (let dz = -4; dz <= 4; dz++) {
    const b = d.getBlock({ x: l.x + dx, y: l.y + dy, z: l.z + dz });
    if (b && re.test(b.typeId)) return true;
  }
  return false;
}
const since = (p, k) => U.get(p, k, 0) - U.get(p, 'base', 0);

// ---------------------------------------------------------------- クエスト（ジャバ版と おなじ 17こ）
export const Q = [
  { name: '原木を16こ集めよう', exp: 10,
    desc: ['まずは 家づくりの 材料じゃ。', '木を たたいて 原木を 16こ 集めてきておくれ。'],
    check: (p) => U.count(p, (it) => LOG.test(it.typeId)) >= 16, prog: (p) => [U.count(p, (it) => LOG.test(it.typeId)), 16],
    done: ['おお、りっぱな 原木じゃ！ 夜道の おともに たいまつを あげよう。'], reward: (p) => U.giveId(p, 'minecraft:torch', 16) },
  { name: '作業台を置こう', exp: 15,
    desc: ['ものづくりには 作業台が かかせん。', '作業台を 作って 地面に 置いてみるのじゃ。'],
    check: (p) => U.get(p, 'bench', false),
    done: ['うむ！ これで いろいろな 道具が 作れるぞ。 はらが へっては 何も できん。パンを 持っていけ。'], reward: (p) => U.giveId(p, 'minecraft:bread', 6) },
  { name: '武器をつくろう', exp: 20,
    desc: ['夜には 魔物が うろつく。身を守る 武器が いるのう。', '剣か オノを 1つ 作ってくるのじゃ。'],
    check: (p) => U.count(p, (it) => WEAPON.test(it.typeId)) > 0 || WEAPON.test(offhand(p)?.typeId ?? ''),
    done: ['よい構えじゃ。けがを したら この やくそうを 使うのじゃぞ。'], reward: (p) => U.give(p, herb(2)) },
  { name: '家をたてよう', exp: 40,
    desc: ['つぎは 家じゃ。屋根を かけて、とびらを つけ、たいまつで 明かりを ともす。',
      'できたら その家の 中に 入ってみるのじゃ。（とびらと明かりは 4ブロック以内）'],
    check: (p) => indoors(p) && near(p, /door/) && near(p, LIGHT),
    done: ['見事な 家じゃ！ これで 夜も ひと安心じゃな。', 'ベッドも 置くと よい。ひとつ 持っていきなさい。', 'それと、村の 名馬を よぶ 笛じゃ。遠出に つかうと よい。'],
    reward: (p) => { U.giveId(p, 'minecraft:bed', 1); giveWhistle(p, 'horse'); } },
  { name: 'ベッドで眠ろう', exp: 30,
    desc: ['つかれを とるには 寝床じゃな。', '家に ベッドを 置いて、夜に 眠ってみるのじゃ。'],
    start: (p) => U.set(p, 'base', U.get(p, 'sleeps', 0)), check: (p) => since(p, 'sleeps') >= 1,
    done: ['よく 眠れたかの？ 朝の 村は 気持ちが いいじゃろう。', '鉄を 少し 分けてやろう。'], reward: (p) => U.giveId(p, 'minecraft:iron_ingot', 5) },
  { name: '魔物を10体たおそう', exp: 60,
    desc: ['村の まわりの 魔物を へらしてくれんか。', '10体 たおしたら 報告に きておくれ。'],
    start: (p) => U.set(p, 'base', U.get(p, 'kills', 0)), check: (p) => since(p, 'kills') >= 10, prog: (p) => [since(p, 'kills'), 10],
    done: ['たのもしい！ その調子じゃ。やくそうを 持っていきなさい。'], reward: (p) => U.give(p, herb(3)) },
  { name: '鉄の剣とよろいをそろえよう', exp: 80,
    desc: ['東の 地で「しじまのゴーレム」が 目を さまそうとしておる。村を こわした 張本人じゃ。',
      '鉄の剣（またはそれより強い剣）と 鉄のよろい（胸当て）を そろえるのじゃ。'],
    check: (p) => (U.count(p, (it) => GOODSWORD.test(it.typeId)) > 0 || GOODSWORD.test(offhand(p)?.typeId ?? '')) && hasArmor(p),
    done: ['りっぱな 装備じゃ。これなら ゴーレムとも 戦えよう。', 'この 盾も 持っていけ。'], reward: (p) => U.giveId(p, 'minecraft:shield', 1) },
  { name: 'しじまのゴーレムをたおそう', exp: 300, boss: 'golem',
    desc: ['いよいよじゃ。ゴーレムは 村の 東に あらわれる。', 'やつが こぶしを ふりあげると 地面が 赤く 光る。ジャンプして かわすのじゃ！', 'やくそうを わすれずにな。'],
    start: (p) => summonNearElder(p, 'golem'),
    done: ['……なんと！ ゴーレムを たおしたのか！', 'おぬしこそ 真の ビルダーじゃ。これを うけとってくれ。'],
    reward: (p) => U.give(p, named('minecraft:diamond_pickaxe', '§6ビルダーハンマー', ['§7村を よみがえらせた あかし'])) },
  { name: '空の覇者ヴァルガをたおそう', exp: 500, boss: 'varga',
    desc: ['ゴーレムが たおれ、空の 主が 怒っておる……。', '巨大な 飛竜「ヴァルガ」が 村の 空に あらわれる。', '炎の 吐息に 気をつけ、足もとが 赤く 光ったら すぐ はなれるのじゃ！'],
    start: (p) => summonNearElder(p, 'varga'),
    done: ['空が……晴れていく。おぬしは 伝説の 勇者じゃ！', 'この 竜のつばさを 持っていけ。'],
    reward: (p) => { U.give(p, named('minecraft:elytra', '§c竜のつばさ')); U.giveId(p, 'minecraft:firework_rocket', 32); } },
  { name: '交易の町をたずねよう', exp: 100, map: 'town',
    desc: ['旅の商人から 聞いたのじゃが、この先に「交易の町 ベルン」が あるそうじゃ。', '武器屋・防具屋・道具屋に 宿屋まで ある にぎやかな 町じゃよ。地図を あげよう。', '（地図を 手に持つと 方角と きょりが わかる）'],
    check: (p) => U.get(p, 'town', false),
    done: ['町は どうじゃった？ エメラルドが あれば 強い 武器も 買えるぞ。', 'おこづかいじゃ。'], reward: (p) => U.giveId(p, 'minecraft:emerald', 10) },
  { name: '宝の地図の宝を掘りあてよう', exp: 120, map: 'treasure',
    desc: ['むかし この あたりを あらした 海賊が、宝を うめたという 言い伝えが あってのう。', 'この 古い 地図の しるしの 下を 掘ってみるのじゃ。（町の 地図屋でも 買えるぞ）'],
    check: (p) => U.get(p, 'dig', false),
    done: ['ほっほう、ほんとうに 宝が あったとは！', 'わしからも 金のりんごを あげよう。'], reward: (p) => U.giveId(p, 'minecraft:golden_apple', 2) },
  { name: 'まものの巣の主オーガをたおそう', exp: 300, map: 'dungeon',
    desc: ['地下に「まものの巣」と よばれる ダンジョンが ある。魔物が わいてくる 元凶じゃ。', 'いちばん 奥の 主の間に 巨大な オーガが おる。オノを ふりかぶったら はなれるのじゃぞ。', '宝箱には ミミックが まざっておるから 気をつけてな。'],
    check: (p) => U.get(p, 'ogre', false),
    done: ['巣の主を たおしたか！ これで 魔物も へるじゃろう。', 'ダイヤモンドを 持っていけ。'], reward: (p) => U.giveId(p, 'minecraft:diamond', 3) },
  { name: '古代王ゼルグをしずめよう', exp: 600, map: 'ancient',
    desc: ['遠い 地に「古代都市 ルミナス」の 遺跡が ある。', 'そこには 死してなお 都を まもる 古代王ゼルグが ねむっておる。', '王冠が 光ったら いかずちが ふる。青い 輪から すぐ はなれるのじゃ！'],
    check: (p) => U.get(p, 'zerg', false),
    done: ['……王の 魂は しずまったか。おぬしは まことの 勇者じゃ。', 'この 古代の 王冠を うけとってくれ。'],
    reward: (p) => { U.giveId(p, 'minecraft:netherite_ingot', 1); U.give(p, named('minecraft:golden_helmet', '§b古代王の冠', undefined, { protection: 4, unbreaking: 3 })); } },
  { name: 'こおりの女王セリシアをたおそう', exp: 350, map: 'icecastle',
    desc: ['北の 雪国に「こおりの城」が ある。女王セリシアが 永遠の 冬を まねいておる。', 'ふぶきの あとには つららが ふる。白い 輪から はなれるのじゃ。'],
    check: (p) => U.get(p, 'ice', false),
    done: ['雪どけの 知らせが とどいたぞ！ さすがじゃ。'], reward: (p) => U.giveId(p, 'minecraft:diamond', 4) },
  { name: 'ファラオ アンクをしずめよう', exp: 400, map: 'pyramid',
    desc: ['砂漠の「大ピラミッド」には、ファラオの 亡霊が ねむっておる。', 'すなあらしと のろいに 気をつけよ。ミイラの 手下も おるぞ。'],
    check: (p) => U.get(p, 'phar', false),
    done: ['王の 魂は しずまったようじゃ。砂漠にも 平和が もどろう。'], reward: (p) => U.giveId(p, 'minecraft:gold_block', 6) },
  { name: 'てんくうの塔の かぜの王をたおそう', exp: 450, map: 'tower',
    desc: ['雲を つきぬける「てんくうの塔」の 屋上に、かぜの王 テンペストが おる。', '9階まで はしごで のぼるのじゃ。たつまきに まきあげられたら 落ちないようにな。'],
    check: (p) => U.get(p, 'wind', false),
    done: ['空まで 制したか！ もう おぬしに 行けぬ 場所は ないのう。'], reward: (p) => U.giveId(p, 'minecraft:netherite_ingot', 1) },
  { name: '村人を3人まねこう', exp: 150,
    desc: ['村を にぎやかに したいのう。', 'わしの まわり（32ブロック以内）に 村人を 3人 住まわせてくれんか。', '（ゾンビ村人を 治したり、村から 連れてきたり しよう）'],
    check: () => villagersNearElder() >= 3, prog: () => [villagersNearElder(), 3],
    done: ['ここは もう りっぱな 村じゃ！ ほんとうに ありがとう、ビルダーよ。', 'これは 村からの お礼じゃ。'],
    reward: (p) => { U.giveId(p, 'minecraft:emerald', 16); U.giveId(p, 'minecraft:golden_apple', 2); } },
];

function hasArmor(p) {
  const ok = /^minecraft:(iron|diamond|netherite)_chestplate$/;
  return ok.test(U.equipped(p, EquipmentSlot.Chest)?.typeId ?? '') || U.count(p, (it) => ok.test(it.typeId)) > 0;
}

export const qi = (p) => U.get(p, 'q', 0);
export function questName(p) { return Q[qi(p)]?.name ?? 'すべて達成！'; }
export function questProgress(p) {
  const q = Q[qi(p)];
  if (!q?.prog || U.get(p, 'ready', false)) return '';
  const [a, b] = q.prog(p);
  return `§7すすみぐあい　§f${Math.min(a, b)} / ${b}`;
}

function startQuest(p, i) {
  const q = Q[i];
  if (!q) return;
  elderSay(p, ...q.desc);
  U.msg(p, `§e▶ クエスト：§l${q.name}`);
  q.start?.(p);
  if (q.map) giveMap(p, q.map);
}

export function setReady(p) {
  if (U.get(p, 'ready', false)) return;
  U.set(p, 'ready', true);
  U.title(p, '§6§lクエスト達成！', '村長ポルカに 報告しよう', 60);
  U.psound(p, 'random.toast', 0.6, 1.2);
}

function report(p) {
  const i = qi(p), q = Q[i];
  U.set(p, 'ready', false);
  elderSay(p, ...q.done);
  q.reward(p);
  U.msg(p, `§a${q.exp} の けいけんちを もらった。`);
  U.set(p, 'q', i + 1);
  U.psound(p, 'mob.villager.yes', 1, 1);
  gain(p, q.exp);
  if (i + 1 < Q.length) startQuest(p, i + 1);
  else { elderSay(p, 'これからは 村を 思うままに 広げておくれ。わしは いつでも ここに おるぞ。'); U.msg(p, '§6★ すべての クエストを 達成した！ おめでとう！'); }
}

// 10tick ごと：いまの クエストが できたか しらべる
export function questTick(p) {
  if (!U.get(p, 'intro', false) || U.get(p, 'ready', false)) return;
  const q = Q[qi(p)];
  if (!q || !q.check) return;
  if (q.check(p)) setReady(p);
}

// ボスを たおしたとき（ゴーレム・ヴァルガ）
export function bossQuestDone(key) {
  for (const p of world.getPlayers()) {
    const q = Q[qi(p)];
    if (q && q.boss === key && U.get(p, 'intro', false)) setReady(p);
  }
}

// ---------------------------------------------------------------- 村長
export function elderPos() {
  const s = U.wget('elderPos');
  return s ? JSON.parse(s) : undefined;
}
export function findElder() {
  const pos = elderPos();
  const opt = pos ? { type: 'tsumiki:npc', location: pos, maxDistance: 64 } : { type: 'tsumiki:npc' };
  try { return U.OW().getEntities(opt).find((e) => e.getDynamicProperty('role') === 'elder'); } catch { return undefined; }
}
export function spawnNpc(dim, loc, role, name, skin) {
  const e = dim.spawnEntity('tsumiki:npc', loc);
  e.setDynamicProperty('role', role);
  e.nameTag = name;
  try { e.triggerEvent(`tsumiki:skin_${skin}`); } catch { }
  U.fxn(dim, 'minecraft:villager_happy', U.add(loc, U.v3(0, 1, 0)), 0.4, 0.8, 0.4, 12);
  return e;
}
export function placeElder(p) {
  const old = findElder();
  if (old) old.remove();
  const v = p.getViewDirection();
  const l = p.location;
  const loc = { x: Math.floor(l.x + v.x * 3) + 0.5, y: Math.floor(l.y), z: Math.floor(l.z + v.z * 3) + 0.5 };
  spawnNpc(p.dimension, loc, 'elder', '§6§l村長ポルカ', 0);
  U.wset('elderPos', JSON.stringify(loc));
  U.sound(p.dimension, 'mob.villager.yes', loc);
}
export function ensureElder(p) {
  if (U.wget('elderPos')) return;
  placeElder(p);
}
export function callElder(p) {
  placeElder(p);
  U.msg(p, '§a村長ポルカを 目の前に よびました。');
}
function villagersNearElder() {
  const pos = elderPos();
  if (!pos) return 0;
  try { return U.OW().getEntities({ type: 'minecraft:villager_v2', location: pos, maxDistance: 32 }).length; } catch { return 0; }
}
function summonNearElder(p, key) {
  if (bossAlive(key)) return;
  const pos = elderPos() ?? p.location;
  if (key === 'golem') {
    const x = Math.floor(pos.x) + 24, z = Math.floor(pos.z);
    const y = U.ground(U.OW(), x, z);
    summonBoss('golem', U.OW(), { x: x + 0.5, y: (y ?? pos.y) + 1, z: z + 0.5 });
  } else {
    summonBoss('varga', U.OW(), { x: pos.x, y: pos.y + 30, z: pos.z - 20 });
  }
}

export async function showQuest(p) {
  const q = Q[qi(p)];
  const body = q ? `${q.desc.join('\n')}\n\n§e▶ ${q.name}\n${questProgress(p)}${U.get(p, 'ready', false) ? '\n§6達成！ 村長に 報告しよう' : ''}` : 'すべての クエストを 達成した！';
  await new ActionFormData().title('§6§lいまの クエスト').body(body).button('とじる').show(p);
}

export async function elderTalk(p, elder) {
  U.psound(p, 'mob.villager.idle', 1, 0.8);
  if (!U.get(p, 'intro', false)) {
    elderSay(p, 'おお……目を さましたか、旅の人よ。', 'ここは かつて にぎやかだった ハラッパ村じゃ。',
      '「しじまのゴーレム」が あばれ、村は こわされ 人々も ちりぢりに なってしもうた。',
      'じゃが おぬしの手には ものを「つくる力」が やどっておる。', 'ブロックを 積みあげ、この村を もう一度 よみがえらせてくれんか。');
    U.set(p, 'intro', true);
    startQuest(p, 0);
    elderSay(p, 'さて、おぬしには 役職を えらんでもらおう。');
    return jobMenu(p, true);
  }
  if (U.get(p, 'ready', false)) return report(p);
  const i = qi(p), q = Q[i];
  if (!q) elderSay(p, '村が どんどん にぎやかに なっていくのう。');
  else {
    elderSay(p, 'こまったことが あれば いつでも 来るのじゃぞ。');
    if (q.boss && !bossAlive(q.boss)) q.start(p);
  }
  const f = new ActionFormData().title('§6§l村長ポルカ').body(q ? `${q.desc.join('\n')}\n\n§e▶ ${q.name}\n${questProgress(p)}` : '村が どんどん にぎやかに なっていくのう。');
  const btn = [];
  f.button('§lわかった'); btn.push('ok');
  f.button('§l役職を えらぶ／かえる'); btn.push('job');
  if (q?.map) { f.button('§l地図を もう一度 もらう'); btn.push('map'); }
  const r = await f.show(p);
  if (r.canceled || r.selection === undefined) return;
  const b = btn[r.selection];
  if (b === 'job') return jobMenu(p);
  if (b === 'map' && q?.map) giveMap(p, q.map);
}
