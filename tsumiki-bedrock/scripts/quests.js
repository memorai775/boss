// 村長ポルカと クエスト
import { world, ItemStack, Potions } from '@minecraft/server';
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

// ---------------------------------------------------------------- クエスト（魔物たいじ だけ）
const STRONG = ['e_fire', 'e_ice', 'e_poison', 'wyvern', 'treant', 'darkknight', 'silverknight', 'bogwitch'];
const killQ = (n) => ({ start: (p) => U.set(p, 'qk', 0), check: (p) => U.get(p, 'qk', 0) >= n, prog: (p) => [U.get(p, 'qk', 0), n] });
/** @type {any[]} */
export const Q = [
  { name: '魔物を5体たおそう', exp: 20, kill: 'any', ...killQ(5),
    desc: ['王都の 外には 夜になると 魔物が うろつく。', 'まずは 5体 たおして、うでを ためしてくるのじゃ。'],
    done: ['なかなかの うでまえじゃ！ けがを したら この やくそうを 使うのじゃぞ。'], reward: (p) => { U.give(p, herb(3)); U.giveId(p, 'minecraft:bread', 8); } },
  { name: '妖精の森の魔物を5体たおそう', exp: 60, kill: ['pixie', 'shroom', 'treant'], ...killQ(5),
    desc: ['ふつうの 森は いつのまにか「妖精の森」に かわってしまった。', 'いたずらようせいや おどりキノコが 旅人を こまらせておる。5体 たおしてきておくれ。'],
    done: ['森も 少しは しずかに なったじゃろう。', '遠出に つかう 名馬の 笛を あげよう。'], reward: (p) => giveWhistle(p, 'horse') },
  { name: '魔物を20体たおそう', exp: 80, kill: 'any', ...killQ(20),
    desc: ['魔物の 数が へらん。王都の まわりを 守ってくれんか。', '20体 たおしたら 報告に きておくれ。'],
    done: ['たのもしい！ 鉄と 盾を 持っていけ。'], reward: (p) => { U.giveId(p, 'minecraft:iron_ingot', 6); U.giveId(p, 'minecraft:shield', 1); } },
  { name: 'しじまのゴーレムをたおそう', exp: 300, boss: 'golem',
    desc: ['北の 門の 外に「しじまのゴーレム」が あらわれた！', 'やつが こぶしを ふりあげると 地面が 赤く 光る。ジャンプして かわすのじゃ！', 'やくそうを わすれずにな。'],
    start: (p) => summonNearElder(p, 'golem'),
    done: ['……なんと！ ゴーレムを たおしたのか！', 'おぬしこそ 真の 勇者じゃ。この 剣を うけとってくれ。'],
    reward: (p) => U.give(p, named('minecraft:diamond_sword', '§6勇者のつるぎ', ['§7王都を 守った あかし'], { sharpness: 2, unbreaking: 2 })) },
  { name: '毒の沼の魔物を5体たおそう', exp: 120, kill: ['toxslime', 'bogman', 'bogwitch'], ...killQ(5),
    desc: ['沼地は 毒の 霧に つつまれた「毒の沼」と なった。', 'どくぬまスライムや ぬまの もうじゃを 5体 たおすのじゃ。毒には 気をつけよ。'],
    done: ['よく 毒に まけなんだ。金のりんごを あげよう。'], reward: (p) => U.giveId(p, 'minecraft:golden_apple', 2) },
  { name: 'まものの巣の主オーガをたおそう', exp: 300, map: 'dungeon',
    desc: ['地下に「まものの巣」と よばれる ダンジョンが ある。魔物が わいてくる 元凶じゃ。', 'いちばん 奥の 主の間に 巨大な オーガが おる。オノを ふりかぶったら はなれるのじゃぞ。', '宝箱には ミミックが まざっておるから 気をつけてな。'],
    check: (p) => U.get(p, 'ogre', false),
    done: ['巣の主を たおしたか！ これで 魔物も へるじゃろう。', 'ダイヤモンドを 持っていけ。'], reward: (p) => U.giveId(p, 'minecraft:diamond', 3) },
  { name: '魔の森の魔物を5体たおそう', exp: 150, kill: ['shadowbeast', 'wisp', 'darkknight'], ...killQ(5),
    desc: ['暗い 森は 日の光も とどかぬ「魔の森」に なった。', 'かげのけものや まよいびの おにびを 5体 たおしてきておくれ。'],
    done: ['魔の森から ぶじに もどったか。エメラルドを あげよう。'], reward: (p) => U.giveId(p, 'minecraft:emerald', 10) },
  { name: '強敵を3体たおそう', exp: 200, kill: 'strong', ...killQ(3),
    desc: ['光を まとった 強敵や、森の 奥に ひそむ 大物が おる。', '騎士・魔女・大樹・ひりゅう など、強敵を 3体 たおすのじゃ。'],
    done: ['強敵を 3体も！ ダイヤモンドを 持っていけ。'], reward: (p) => U.giveId(p, 'minecraft:diamond', 2) },
  { name: '白銀の森の魔物を5体たおそう', exp: 180, kill: ['silverbug', 'icefairy', 'silverknight'], ...killQ(5),
    desc: ['シラカバの 森は しろがねに かがやく「白銀の森」に なった。', 'ぎんいろの甲虫や こおりのようせいを 5体 たおしてきておくれ。'],
    done: ['うつくしい 森じゃったろう？ これは おれいじゃ。'], reward: (p) => { U.giveId(p, 'minecraft:golden_apple', 1); U.giveId(p, 'minecraft:emerald', 8); } },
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
  { name: '空の覇者ヴァルガをたおそう', exp: 500, boss: 'varga',
    desc: ['王都の 空に 巨大な 飛竜「ヴァルガ」が あらわれた！', '炎の 吐息に 気をつけ、足もとが 赤く 光ったら すぐ はなれるのじゃ！'],
    start: (p) => summonNearElder(p, 'varga'),
    done: ['空が……晴れていく。おぬしは 伝説の 勇者じゃ！', 'この 竜のつばさを 持っていけ。'],
    reward: (p) => { U.give(p, named('minecraft:elytra', '§c竜のつばさ')); U.giveId(p, 'minecraft:firework_rocket', 32); } },
  { name: '古代王ゼルグをしずめよう', exp: 600, map: 'ancient',
    desc: ['遠い 地に「古代都市 ルミナス」の 遺跡が ある。', 'そこには 死してなお 都を まもる 古代王ゼルグが ねむっておる。', '王冠が 光ったら いかずちが ふる。青い 輪から すぐ はなれるのじゃ！'],
    check: (p) => U.get(p, 'zerg', false),
    done: ['……王の 魂は しずまったか。おぬしは まことの 勇者じゃ。', 'この 古代の 王冠を うけとってくれ。'],
    reward: (p) => { U.giveId(p, 'minecraft:netherite_ingot', 1); U.give(p, named('minecraft:golden_helmet', '§b古代王の冠', undefined, { protection: 4, unbreaking: 3 })); } },
  { name: '魔物を100体たおそう', exp: 800, kill: 'any', ...killQ(100),
    desc: ['さいごの たのみじゃ。', 'この 世界から 魔物の おそれを なくすため、100体 たおしてきておくれ。'],
    done: ['100体……！ おぬしの 名は 王都の 歴史に きざまれるじゃろう。', '王家の 宝を さずけよう。'],
    reward: (p) => { U.giveId(p, 'minecraft:enchanted_golden_apple', 1); U.giveId(p, 'minecraft:emerald', 32); } },
];

/** 魔物を たおしたとき（mobs.js から）。key は tsumiki の 魔物名、ふつうの 魔物は undefined */
export function questKill(p, key) {
  if (!U.get(p, 'intro', false) || U.get(p, 'ready', false)) return;
  const q = Q[qi(p)];
  if (!q?.kill) return;
  const ok = q.kill === 'any' || (q.kill === 'strong' ? STRONG.includes(key) : q.kill.includes(key));
  if (ok) U.addv(p, 'qk', 1);
}

/** 前の 版の クエストの すすみぐあいを なくして はじめから */
export function questMigrate(p) {
  if (U.get(p, 'qv', 0) === 2) return;
  U.set(p, 'qv', 2);
  U.set(p, 'q', 0);
  U.set(p, 'qk', 0);
  U.set(p, 'ready', false);
  if (U.get(p, 'intro', false)) Q[0].start(p);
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
  U.bar(p, `§a${q.exp} の けいけんちを もらった`, 60);
  U.set(p, 'q', i + 1);
  U.psound(p, 'mob.villager.yes', 1, 1);
  gain(p, q.exp);
  if (i + 1 < Q.length) startQuest(p, i + 1);
  else { elderSay(p, 'これで 世界も 平和に なろう。わしは いつでも この 広場に おるぞ。'); U.msg(p, '§6★ すべての クエストを 達成した！ おめでとう！'); }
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
/** 王都の しかけブロックから 村長を 立たせる */
export function placeElderAt(dim, loc) {
  const old = findElder();
  if (old) old.remove();
  spawnNpc(dim, loc, 'elder', '§6§l村長ポルカ', 0);
  U.wset('elderPos', JSON.stringify(loc));
}
export function ensureElder(p) {
  // 村長は 王都が できたときに 広場に 立つ。王都が ないまま 2分 たっても いなければ 目の前に よぶ
  if (U.wget('elderPos')) return;
  U.later(2400, () => { if (!U.wget('elderPos') && U.valid(p)) placeElder(p); });
}
export function callElder(p) {
  placeElder(p);
  U.msg(p, '§a村長ポルカを 目の前に よびました。');
}
function summonNearElder(p, key) {
  if (bossAlive(key)) return;
  const pos = elderPos() ?? p.location;
  if (key === 'golem') {  // 王都の 北の 門の 外
    const x = Math.floor(pos.x) - 4, z = Math.floor(pos.z) - 42;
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
    elderSay(p, 'おお……よくぞ 来た、旅の人よ。', 'ここは「はじまりの王都 アルテア」。わしは 村長の ポルカじゃ。',
      '近ごろ 森や 沼が ふしぎな 幻想の 土地に かわり、魔物が ふえて こまっておる。',
      'おぬしには 魔物を たおす 力が ある。どうか この 世界を 守ってくれんか。');
    U.set(p, 'intro', true);
    startQuest(p, 0);
    elderSay(p, 'さて、おぬしには 役職を えらんでもらおう。');
    return jobMenu(p, true);
  }
  if (U.get(p, 'ready', false)) return report(p);
  const i = qi(p), q = Q[i];
  if (!q) elderSay(p, 'おぬしの おかげで 王都は 平和じゃ。');
  else {
    elderSay(p, 'こまったことが あれば いつでも 来るのじゃぞ。');
    if (q.boss && !bossAlive(q.boss)) q.start(p);
  }
  const f = new ActionFormData().title('§6§l村長ポルカ').body(q ? `${q.desc.join('\n')}\n\n§e▶ ${q.name}\n${questProgress(p)}` : 'おぬしの おかげで 王都は 平和じゃ。');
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
