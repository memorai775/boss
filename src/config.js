// ゲーム全体の定数・バランス設定（クライアントにも welcome メッセージで送られる）

const ARENA = { w: 1600, h: 900 };
const TICK_RATE = 30;
const MAX_PLAYERS = 4;

const PLAYER = {
  r: 14,
  speed: 270,
  hp: 100,
  dashSpeed: 820,
  dashTime: 0.17,
  dashCd: 1.1,
  reviveTime: 2.5,
  reviveRadius: 60,
  reviveHpRatio: 0.4,
  hitInvuln: 0.55,
};

// 武器: dmg=1発ダメージ, rate=毎秒発射数, pellets=同時弾数, life=弾の寿命(秒)
const WEAPONS = {
  blaster: {
    name: 'ブラスター', cost: 0, dmg: 10, rate: 6, speed: 950, spread: 0.03,
    pellets: 1, life: 1.2, pierce: 0, r: 5, multiAdd: 1,
    desc: '扱いやすい標準武器。',
  },
  minigun: {
    name: 'ミニガン', cost: 300, dmg: 4.2, rate: 17, speed: 1000, spread: 0.13,
    pellets: 1, life: 1.0, pierce: 0, r: 4, multiAdd: 1,
    desc: '圧倒的連射。弾はばらける。',
  },
  shotgun: {
    name: 'ショットガン', cost: 300, dmg: 7.5, rate: 2.3, speed: 820, spread: 0.32,
    pellets: 6, life: 0.42, pierce: 0, r: 4, multiAdd: 2,
    desc: '射程は短いが近距離で最大火力。',
  },
  railgun: {
    name: 'レールガン', cost: 450, dmg: 66, rate: 1.05, speed: 2000, spread: 0,
    pellets: 1, life: 0.9, pierce: 99, r: 7, multiAdd: 1,
    desc: '一撃必殺の貫通弾。会心と好相性。',
  },
};

// 強化: 価格 = base * growth^現在レベル
const UPGRADES = {
  dmg:   { name: '攻撃力',       desc: 'ダメージ +20%',          base: 120, growth: 1.5,  max: 10 },
  rate:  { name: '連射速度',     desc: '発射速度 +12%',          base: 120, growth: 1.5,  max: 10 },
  multi: { name: 'マルチショット', desc: '同時発射数アップ',       base: 380, growth: 2.0,  max: 3 },
  crit:  { name: '会心',         desc: '会心率 +8%（会心は2.2倍）', base: 140, growth: 1.55, max: 6 },
  hp:    { name: '最大HP',       desc: '最大HP +25',             base: 100, growth: 1.45, max: 8 },
  dash:  { name: 'ダッシュ',     desc: 'ダッシュCD -12%',         base: 110, growth: 1.6,  max: 5 },
  regen: { name: '自己再生',     desc: '毎秒HP +1.2',            base: 180, growth: 1.7,  max: 4 },
};

const START_GOLD = 200;
// フェーズ i をクリアした時に全員がもらえる報酬
const PHASE_REWARD = [550, 700, 850, 0];
const SURVIVAL_BONUS = 150; // そのフェーズで一度もダウンしなかった
const MVP_BONUS = 100;      // そのフェーズの与ダメージ1位

const PHASES = [
  { name: '第一相「覚醒」',   hp: 3600,  enrage: 120, color: '#ff4d6d' },
  { name: '第二相「螺旋」',   hp: 5600,  enrage: 150, color: '#ff9f1c' },
  { name: '第三相「眷属」',   hp: 7600,  enrage: 170, color: '#b15cff' },
  { name: '最終相「終焉」',   hp: 10000, enrage: 200, color: '#00e5ff' },
];

const DIFFICULTY = {
  normal:    { name: 'ノーマル',   hp: 0.75, dmg: 0.75, speed: 0.9,  rate: 0.85 },
  hard:      { name: 'ハード',     hp: 1.0,  dmg: 1.0,  speed: 1.0,  rate: 1.0 },
  nightmare: { name: 'ナイトメア', hp: 1.25, dmg: 1.35, speed: 1.12, rate: 1.15 },
};

const BOSS = { r: 62, contactDmg: 30, name: '虚冥の王 ヴァル=ゼクト' };

const SHOP_TIME = 45;

function upgradeCost(key, level) {
  const u = UPGRADES[key];
  return Math.round(u.base * Math.pow(u.growth, level) / 10) * 10;
}

// 人数によるボスHP倍率
function hpScale(n) {
  return 1 + 0.8 * (Math.max(1, n) - 1);
}

module.exports = {
  ARENA, TICK_RATE, MAX_PLAYERS, PLAYER, WEAPONS, UPGRADES, START_GOLD,
  PHASE_REWARD, SURVIVAL_BONUS, MVP_BONUS, PHASES, DIFFICULTY, BOSS, SHOP_TIME,
  upgradeCost, hpScale,
};
