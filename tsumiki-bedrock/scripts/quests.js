// 村長ポルカと クエスト
import { world, ItemStack, Potions } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import * as U from './util.js';
import { gain, jobMenu } from './player.js';
import { giveMap, giveWhistle } from './world.js';
import { summonBoss, bossAlive } from './bosses.js';

const ELDER = '§6§l村長ポルカ';
export function elderSay(p, ...lines) { U.say(p, ELDER, lines); }

export function herb(n = 1, strong = false) {
  let s;
  try { s = Potions.resolve(strong ? 'minecraft:strong_healing' : 'minecraft:healing', 'Consume'); } catch { s = new ItemStack('minecraft:potion', 1); }
  s.amount = n;
  s.nameTag = strong ? '§a上薬草' : '§a薬草';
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
  { name: '魔物を5体倒そう', exp: 20, kill: 'any', ...killQ(5),
    desc: ['王都の外には夜になると魔物がうろつく。', 'まずは 5体倒して、腕を試してくるのじゃ。'],
    done: ['なかなかの腕前じゃ！怪我をしたらこの薬草を使うのじゃぞ。'], reward: (p) => { U.give(p, herb(3)); U.giveId(p, 'minecraft:bread', 8); } },
  { name: '妖精の森の魔物を5体倒そう', exp: 60, kill: ['pixie', 'shroom', 'treant'], ...killQ(5),
    desc: ['普通の森はいつの間にか「妖精の森」に変わってしまった。', 'いたずら妖精や踊りキノコが旅人を困らせておる。5体倒して来ておくれ。'],
    done: ['森も少しは静かになったじゃろう。', '遠出に使う名馬の笛をあげよう。'], reward: (p) => giveWhistle(p, 'horse') },
  { name: '魔物を20体倒そう', exp: 80, kill: 'any', ...killQ(20),
    desc: ['魔物の数が減らん。王都の周りを守ってくれんか。', '20体倒したら報告に来ておくれ。'],
    done: ['頼もしい！鉄と盾を持っていけ。'], reward: (p) => { U.giveId(p, 'minecraft:iron_ingot', 6); U.giveId(p, 'minecraft:shield', 1); } },
  { name: 'しじまのゴーレムを倒そう', exp: 300, boss: 'golem',
    desc: ['北の門の外に「しじまのゴーレム」が現れた！', 'やつが拳を振り上げると地面が赤く光る。ジャンプしてかわすのじゃ！', '薬草を忘れずにな。'],
    start: (p) => summonNearElder(p, 'golem'),
    done: ['……なんと！ゴーレムを倒したのか！', 'おぬしこそ真の勇者じゃ。この剣を受け取ってくれ。'],
    reward: (p) => U.give(p, named('minecraft:diamond_sword', '§6勇者の剣', ['§7王都を守った証'], { sharpness: 2, unbreaking: 2 })) },
  { name: '毒の沼の魔物を5体倒そう', exp: 120, kill: ['toxslime', 'bogman', 'bogwitch'], ...killQ(5),
    desc: ['沼地は毒の霧に包まれた「毒の沼」となった。', '毒沼スライムや沼の亡者を 5体倒すのじゃ。毒には気をつけよ。'],
    done: ['よく毒に負けなんだ。金のリンゴをあげよう。'], reward: (p) => U.giveId(p, 'minecraft:golden_apple', 2) },
  { name: '魔物の巣の主オーガを倒そう', exp: 300, map: 'dungeon',
    desc: ['地下に「魔物の巣」と呼ばれるダンジョンがある。魔物が湧いてくる元凶じゃ。', '一番奥の主の間に巨大なオーガがおる。斧を振りかぶったら離れるのじゃぞ。', '宝箱にはミミックが混ざっておるから気をつけてな。'],
    check: (p) => U.get(p, 'ogre', false),
    done: ['巣の主を倒したか！これで魔物も減るじゃろう。', 'ダイヤモンドを持っていけ。'], reward: (p) => U.giveId(p, 'minecraft:diamond', 3) },
  { name: '魔の森の魔物を5体倒そう', exp: 150, kill: ['shadowbeast', 'wisp', 'darkknight'], ...killQ(5),
    desc: ['暗い森は日の光も届かぬ「魔の森」になった。', '影の獣や迷い火の鬼火を 5体倒して来ておくれ。'],
    done: ['魔の森から無事に戻ったか。エメラルドをあげよう。'], reward: (p) => U.giveId(p, 'minecraft:emerald', 10) },
  { name: '強敵を3体倒そう', exp: 200, kill: 'strong', ...killQ(3),
    desc: ['光をまとった強敵や、森の奥に潜む大物がおる。', '騎士・魔女・大樹・飛竜など、強敵を 3体倒すのじゃ。'],
    done: ['強敵を 3体も！ダイヤモンドを持っていけ。'], reward: (p) => U.giveId(p, 'minecraft:diamond', 2) },
  { name: '白銀の森の魔物を5体倒そう', exp: 180, kill: ['silverbug', 'icefairy', 'silverknight'], ...killQ(5),
    desc: ['シラカバの森は白銀に輝く「白銀の森」になった。', '銀色の甲虫や氷の妖精を 5体倒して来ておくれ。'],
    done: ['美しい森じゃったろう？これはお礼じゃ。'], reward: (p) => { U.giveId(p, 'minecraft:golden_apple', 1); U.giveId(p, 'minecraft:emerald', 8); } },
  { name: '氷の女王セリシアを倒そう', exp: 350, map: 'icecastle',
    desc: ['北の雪国に「氷の城」がある。女王セリシアが永遠の冬を招いておる。', '吹雪のあとにはつららが降る。白い輪から離れるのじゃ。'],
    check: (p) => U.get(p, 'ice', false),
    done: ['雪解けの知らせが届いたぞ！さすがじゃ。'], reward: (p) => U.giveId(p, 'minecraft:diamond', 4) },
  { name: 'ファラオアンクを鎮めよう', exp: 400, map: 'pyramid',
    desc: ['砂漠の「大ピラミッド」には、ファラオの亡霊が眠っておる。', '砂嵐と呪いに気をつけよ。ミイラの手下もおるぞ。'],
    check: (p) => U.get(p, 'phar', false),
    done: ['王の魂は鎮まったようじゃ。砂漠にも平和が戻ろう。'], reward: (p) => U.giveId(p, 'minecraft:gold_block', 6) },
  { name: '天空の塔の風の王を倒そう', exp: 450, map: 'tower',
    desc: ['雲を突き抜ける「天空の塔」の屋上に、風の王テンペストがおる。', '9階まではしごで登るのじゃ。竜巻に巻き上げられたら落ちないようにな。'],
    check: (p) => U.get(p, 'wind', false),
    done: ['空まで制したか！もうおぬしに行けぬ場所はないのう。'], reward: (p) => U.giveId(p, 'minecraft:netherite_ingot', 1) },
  { name: '空の覇者ヴァルガを倒そう', exp: 500, boss: 'varga',
    desc: ['王都の空に巨大な飛竜「ヴァルガ」が現れた！', '炎の吐息に気をつけ、足元が赤く光ったらすぐ離れるのじゃ！'],
    start: (p) => summonNearElder(p, 'varga'),
    done: ['空が……晴れていく。おぬしは伝説の勇者じゃ！', 'この竜の翼を持っていけ。'],
    reward: (p) => { U.give(p, named('minecraft:elytra', '§c竜の翼')); U.giveId(p, 'minecraft:firework_rocket', 32); } },
  { name: '古代王ゼルグを鎮めよう', exp: 600, map: 'ancient',
    desc: ['遠い地に「古代都市ルミナス」の遺跡がある。', 'そこには死してなお都を守る古代王ゼルグが眠っておる。', '王冠が光ったら雷が降る。青い輪からすぐ離れるのじゃ！'],
    check: (p) => U.get(p, 'zerg', false),
    done: ['……王の魂は鎮まったか。おぬしは真の勇者じゃ。', 'この古代の王冠を受け取ってくれ。'],
    reward: (p) => { U.giveId(p, 'minecraft:netherite_ingot', 1); U.give(p, named('minecraft:golden_helmet', '§b古代王の冠', undefined, { protection: 4, unbreaking: 3 })); } },
  { name: '魔物を100体倒そう', exp: 800, kill: 'any', ...killQ(100),
    desc: ['最後の頼みじゃ。', 'この世界から魔物の恐れをなくすため、100体倒して来ておくれ。'],
    done: ['100体……！おぬしの名は王都の歴史に刻まれるじゃろう。', '王家の宝を授けよう。'],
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
export function questName(p) { return Q[qi(p)]?.name ?? '全て達成！'; }
export function questProgress(p) {
  const q = Q[qi(p)];
  if (!q?.prog || U.get(p, 'ready', false)) return '';
  const [a, b] = q.prog(p);
  return `§7進み具合　§f${Math.min(a, b)} / ${b}`;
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
  U.title(p, '§6§lクエスト達成！', '村長ポルカに報告しよう', 60);
  U.psound(p, 'random.toast', 0.6, 1.2);
}

function report(p) {
  const i = qi(p), q = Q[i];
  U.set(p, 'ready', false);
  elderSay(p, ...q.done);
  q.reward(p);
  U.bar(p, `§a${q.exp}の経験値をもらった`, 60);
  U.set(p, 'q', i + 1);
  U.psound(p, 'mob.villager.yes', 1, 1);
  gain(p, q.exp);
  if (i + 1 < Q.length) startQuest(p, i + 1);
  else { elderSay(p, 'これで世界も平和になろう。わしはいつでもこの広場におるぞ。'); U.msg(p, '§6★ 全てのクエストを達成した！おめでとう！'); }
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
  U.msg(p, '§a村長ポルカを目の前に呼びました。');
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
  const body = q ? `${q.desc.join('\n')}\n\n§e▶ ${q.name}\n${questProgress(p)}${U.get(p, 'ready', false) ? '\n§6達成！村長に報告しよう' : ''}` : '全てのクエストを達成した！';
  await U.showForm(p, new ActionFormData().title('§6§l今のクエスト').body(body).button('閉じる'));
}

export async function elderTalk(p, elder) {
  U.psound(p, 'mob.villager.idle', 1, 0.8);
  if (!U.get(p, 'intro', false)) {
    elderSay(p, 'おお……よくぞ来た、旅の人よ。', 'ここは「始まりの王都アルテア」。わしは村長のポルカじゃ。',
      '近頃森や沼が不思議な幻想の土地に変わり、魔物が増えて困っておる。',
      'おぬしには魔物を倒す力がある。どうかこの世界を守ってくれんか。');
    U.set(p, 'intro', true);
    startQuest(p, 0);
    elderSay(p, 'さて、おぬしには役職を選んでもらおう。');
    await U.flushTalk(p);
    return jobMenu(p, true);
  }
  if (U.get(p, 'ready', false)) return report(p);
  const i = qi(p), q = Q[i];
  if (q?.boss && !bossAlive(q.boss)) q.start(p);
  const f = new ActionFormData().title('§6§l村長ポルカ').body(q ? `${q.desc.join('\n')}\n\n§e▶ ${q.name}\n${questProgress(p)}` : 'おぬしのおかげで王都は平和じゃ。');
  const btn = [];
  f.button('§l分かった'); btn.push('ok');
  f.button('§l役職を選ぶ／変える'); btn.push('job');
  if (q?.map) { f.button('§l地図をもう一度もらう'); btn.push('map'); }
  const r = await U.showForm(p, f);
  if (!r || r.canceled || r.selection === undefined) return;
  const b = btn[r.selection];
  if (b === 'job') return jobMenu(p);
  if (b === 'map' && q?.map) giveMap(p, q.map);
}
