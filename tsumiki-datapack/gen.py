#!/usr/bin/env python3
"""つみきの勇者 データパック生成スクリプト。

python3 gen.py で pack/ を作りなおし、tsumiki-quest.zip を作る。
くりかえしの多いコマンド（部屋判定・討伐けいけんち・クエスト分岐）はここで組み立てる。
"""
import json, os, shutil, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'pack')
NS = 'tsumiki'
files = {}


def j(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def fn(name, lines):
    files[f'data/{NS}/function/{name}.mcfunction'] = '\n'.join(lines) + '\n'


def data(path, obj):
    files[path] = json.dumps(obj, ensure_ascii=False, indent=2) + '\n'


ELDER = {'text': '【村長ポルカ】', 'color': 'gold'}


def elder(*texts):
    return [f'tellraw @s {j([ELDER, {"text": t, "color": "white"}])}' for t in texts]


def info(t, color='aqua'):
    return f'tellraw @s {j({"text": t, "color": color})}'


# ---------------------------------------------------------------- pack.mcmeta
data('pack.mcmeta', {'pack': {
    'description': [{'text': 'つみきの勇者', 'color': 'gold'}, {'text': ' — 村長のクエストとレベルアップ', 'color': 'gray'}],
    'min_format': [121, 0], 'max_format': 999}})

# ---------------------------------------------------------------- タグ・述語・進捗
data('data/minecraft/tags/function/load.json', {'values': [f'{NS}:load']})
data('data/minecraft/tags/function/tick.json', {'values': [f'{NS}:tick']})


def opt(ids):
    return [{'id': i, 'required': False} for i in ids]


data(f'data/{NS}/tags/block/lights.json', {'values': opt([
    'minecraft:torch', 'minecraft:wall_torch', 'minecraft:soul_torch', 'minecraft:soul_wall_torch',
    'minecraft:copper_torch', 'minecraft:copper_wall_torch', 'minecraft:lantern', 'minecraft:soul_lantern',
    'minecraft:glowstone', 'minecraft:sea_lantern', 'minecraft:shroomlight', 'minecraft:campfire',
    'minecraft:soul_campfire', 'minecraft:jack_o_lantern', 'minecraft:end_rod', 'minecraft:redstone_lamp',
    '#minecraft:candles', '#minecraft:lanterns'])})
data(f'data/{NS}/tags/item/weapons.json', {'values': opt([
    'minecraft:wooden_sword', 'minecraft:stone_sword', 'minecraft:copper_sword', 'minecraft:iron_sword',
    'minecraft:golden_sword', 'minecraft:diamond_sword', 'minecraft:netherite_sword', '#minecraft:axes',
    'minecraft:mace', 'minecraft:trident'])})
data(f'data/{NS}/tags/item/good_swords.json', {'values': opt([
    'minecraft:iron_sword', 'minecraft:diamond_sword', 'minecraft:netherite_sword'])})
data(f'data/{NS}/tags/item/good_chest.json', {'values': opt([
    'minecraft:iron_chestplate', 'minecraft:diamond_chestplate', 'minecraft:netherite_chestplate'])})

# 26.3 からは条件の種類を "type" で書く
data(f'data/{NS}/predicate/indoors.json', {'type': 'minecraft:location_check', 'predicate': {'can_see_sky': False}})
data(f'data/{NS}/predicate/chance_gold.json', {'type': 'minecraft:random_chance', 'chance': 0.06})


def kill_adv(name, tag, func):
    data(f'data/{NS}/advancement/{name}.json', {
        'criteria': {'k': {'trigger': 'minecraft:player_killed_entity',
                           'conditions': {'entity': {'type': 'minecraft:entity_properties', 'entity': 'this',
                                                     'predicate': {'minecraft:entity_tags': {'any_of': [tag]}}}}}},
        'rewards': {'function': f'{NS}:{func}'}})


data(f'data/{NS}/advancement/talk.json', {
    'criteria': {'t': {'trigger': 'minecraft:player_interacted_with_entity',
                       'conditions': {'entity': {'type': 'minecraft:entity_properties', 'entity': 'this',
                                                 'predicate': {'minecraft:entity_type': 'minecraft:interaction',
                                                               'minecraft:entity_tags': {'any_of': ['tk.talk']}}}}}},
    'rewards': {'function': f'{NS}:elder/talk'}})
kill_adv('golem_kill', 'tk.golem', 'boss/killed')
kill_adv('gold_kill', 'tk.gold', 'mob/gold_killed')

# ---------------------------------------------------------------- けいけんち表
KILL_EXP = {
    'zombie': 6, 'husk': 7, 'drowned': 7, 'zombie_villager': 6, 'skeleton': 7, 'stray': 8, 'bogged': 8,
    'spider': 6, 'cave_spider': 6, 'creeper': 9, 'slime': 2, 'magma_cube': 3, 'silverfish': 2, 'endermite': 2,
    'enderman': 15, 'witch': 14, 'pillager': 10, 'vindicator': 18, 'evoker': 40, 'ravager': 40, 'vex': 6,
    'phantom': 8, 'blaze': 15, 'ghast': 20, 'wither_skeleton': 18, 'piglin_brute': 20, 'hoglin': 12,
    'zoglin': 12, 'guardian': 12, 'elder_guardian': 120, 'shulker': 15, 'breeze': 25, 'creaking': 20,
    'warden': 200, 'piglin': 8, 'wither': 400, 'ender_dragon': 800, 'parched': 8, 'camel_husk': 10}
CONSTS = sorted(set(KILL_EXP.values()) | {2, 4, 6})

# ---------------------------------------------------------------- クエスト
Q = [
    dict(name='原木を16こ集めよう', exp=10,
         desc=['まずは 家づくりの 材料じゃ。', '木を たたいて 原木を 16こ 集めてきておくれ。'],
         check=['execute store result score @s tk.tmp if items entity @s container.* #minecraft:logs',
                'execute if score @s tk.tmp matches 16.. run function tsumiki:quest/ready'],
         prog=('logs', 16),
         done=['おお、りっぱな 原木じゃ！ 夜道の おともに たいまつを あげよう。'],
         reward=['give @s minecraft:torch 16']),
    dict(name='作業台を置こう', exp=15,
         desc=['ものづくりには 作業台が かかせん。', '作業台を 作って 地面に 置いてみるのじゃ。'],
         check=['execute if score @s tk.bench matches 1.. run function tsumiki:quest/ready'],
         done=['うむ！ これで いろいろな 道具が 作れるぞ。 はらが へっては 何も できん。パンを 持っていけ。'],
         reward=['give @s minecraft:bread 6']),
    dict(name='武器をつくろう', exp=20,
         desc=['夜には 魔物が うろつく。身を守る 武器が いるのう。', '剣か オノを 1つ 作ってくるのじゃ。'],
         check=['execute if items entity @s container.* #tsumiki:weapons run function tsumiki:quest/ready',
                'execute if items entity @s weapon.offhand #tsumiki:weapons run function tsumiki:quest/ready'],
         done=['よい構えじゃ。けがを したら この やくそうを 使うのじゃぞ。'],
         reward=['give @s minecraft:potion[potion_contents={potion:"minecraft:healing"},custom_name={text:"やくそう",color:"green",italic:false}] 2']),
    dict(name='家をたてよう', exp=40,
         desc=['つぎは 家じゃ。屋根を かけて、とびらを つけ、たいまつで 明かりを ともす。',
               'できたら その家の 中に 入ってみるのじゃ。（とびらと明かりは 4ブロック以内）'],
         check=['execute unless predicate tsumiki:indoors run return 0',
                'execute store result score #d tk.tmp run function tsumiki:room/door',
                'execute if score #d tk.tmp matches 0 run return 0',
                'execute store result score #l tk.tmp run function tsumiki:room/light',
                'execute if score #l tk.tmp matches 1.. run function tsumiki:quest/ready'],
         done=['見事な 家じゃ！ これで 夜も ひと安心じゃな。', 'ベッドも 置くと よい。ひとつ 持っていきなさい。', 'それと、村の 名馬を よぶ 笛じゃ。遠出に つかうと よい。'],
         reward=['give @s minecraft:white_bed 1', 'function tsumiki:ride/give/horse']),
    dict(name='ベッドで眠ろう', exp=30,
         desc=['つかれを とるには 寝床じゃな。', '家に ベッドを 置いて、夜に 眠ってみるのじゃ。'],
         start=['scoreboard players operation @s tk.base = @s tk.sleep'],
         check=['scoreboard players operation #t tk.tmp = @s tk.sleep',
                'scoreboard players operation #t tk.tmp -= @s tk.base',
                'execute if score #t tk.tmp matches 1.. run function tsumiki:quest/ready'],
         done=['よく 眠れたかの？ 朝の 村は 気持ちが いいじゃろう。', '鉄を 少し 分けてやろう。'],
         reward=['give @s minecraft:iron_ingot 5']),
    dict(name='魔物を10体たおそう', exp=60,
         desc=['村の まわりの 魔物を へらしてくれんか。', '10体 たおしたら 報告に きておくれ。'],
         start=['scoreboard players operation @s tk.base = @s tk.kills'],
         check=['scoreboard players operation #t tk.tmp = @s tk.kills',
                'scoreboard players operation #t tk.tmp -= @s tk.base',
                'execute if score #t tk.tmp matches 10.. run function tsumiki:quest/ready'],
         prog=('kills', 10),
         done=['たのもしい！ その調子じゃ。やくそうを 持っていきなさい。'],
         reward=['give @s minecraft:potion[potion_contents={potion:"minecraft:healing"},custom_name={text:"やくそう",color:"green",italic:false}] 3']),
    dict(name='鉄の剣とよろいをそろえよう', exp=80,
         desc=['東の 地で「しじまのゴーレム」が 目を さまそうとしておる。村を こわした 張本人じゃ。',
               '鉄の剣（またはそれより強い剣）と 鉄のよろい（胸当て）を そろえるのじゃ。'],
         check=['execute unless items entity @s container.* #tsumiki:good_swords unless items entity @s weapon.offhand #tsumiki:good_swords run return 0',
                'execute if items entity @s armor.chest #tsumiki:good_chest run return run function tsumiki:quest/ready',
                'execute if items entity @s container.* #tsumiki:good_chest run function tsumiki:quest/ready'],
         done=['りっぱな 装備じゃ。これなら ゴーレムとも 戦えよう。', 'この 盾も 持っていけ。'],
         reward=['give @s minecraft:shield 1']),
    dict(name='しじまのゴーレムをたおそう', exp=300,
         desc=['いよいよじゃ。ゴーレムは 村の 東に あらわれる。',
               'やつが こぶしを ふりあげると 地面が 赤く 光る。ジャンプして かわすのじゃ！',
               'やくそうを わすれずにな。'],
         start=['function tsumiki:boss/summon'],
         check=[],
         done=['……なんと！ ゴーレムを たおしたのか！', 'おぬしこそ 真の ビルダーじゃ。これを うけとってくれ。'],
         reward=['give @s minecraft:diamond_pickaxe[custom_name={text:"ビルダーハンマー",color:"gold",italic:false},lore=[{text:"村を よみがえらせた あかし",color:"gray",italic:false}]] 1']),
    dict(name='空の覇者ヴァルガをたおそう', exp=500,
         desc=['ゴーレムが たおれ、空の 主が 怒っておる……。', '巨大な 飛竜「ヴァルガ」が 村の 空に あらわれる。',
               '炎の 吐息に 気をつけ、足もとが 赤く 光ったら すぐ はなれるのじゃ！'],
         start=['function tsumiki:dragon/summon'],
         check=[],
         done=['空が……晴れていく。おぬしは 伝説の 勇者じゃ！', 'この 竜のつばさを 持っていけ。'],
         reward=['give @s minecraft:elytra[custom_name={text:"竜のつばさ",color:"red",italic:false}] 1', 'give @s minecraft:firework_rocket 32']),
    dict(name='交易の町をたずねよう', exp=100,
         desc=['旅の商人から 聞いたのじゃが、この先に「交易の町 ベルン」が あるそうじゃ。',
               '武器屋・防具屋・道具屋に 宿屋まで ある にぎやかな 町じゃよ。地図を あげよう。',
               '（地図を 手に持つと しるしの 場所が わかる）'],
         start=['function tsumiki:map/give/town'],
         check=['execute if score @s tk.town matches 1.. run function tsumiki:quest/ready'],
         done=['町は どうじゃった？ エメラルドが あれば 強い 武器も 買えるぞ。', 'おこづかいじゃ。'],
         reward=['give @s minecraft:emerald 10']),
    dict(name='宝の地図の宝を掘りあてよう', exp=120,
         desc=['むかし この あたりを あらした 海賊が、宝を うめたという 言い伝えが あってのう。',
               'この 古い 地図の 赤い バツじるしの 下を 掘ってみるのじゃ。（町の 地図屋でも 買えるぞ）'],
         start=['function tsumiki:map/give/treasure'],
         check=['execute if score @s tk.dig matches 1.. run function tsumiki:quest/ready'],
         done=['ほっほう、ほんとうに 宝が あったとは！', 'わしからも 金のりんごを あげよう。'],
         reward=['give @s minecraft:golden_apple 2']),
    dict(name='まものの巣の主オーガをたおそう', exp=300,
         desc=['地下に「まものの巣」と よばれる ダンジョンが ある。魔物が わいてくる 元凶じゃ。',
               'いちばん 奥の 主の間に 巨大な オーガが おる。オノを ふりかぶったら はなれるのじゃぞ。',
               '宝箱には ミミックが まざっておるから 気をつけてな。'],
         start=['function tsumiki:map/give/dungeon'],
         check=['execute if score @s tk.ogre matches 1.. run function tsumiki:quest/ready'],
         done=['巣の主を たおしたか！ これで 魔物も へるじゃろう。', 'ダイヤモンドを 持っていけ。'],
         reward=['give @s minecraft:diamond 3']),
    dict(name='古代王ゼルグをしずめよう', exp=600,
         desc=['遠い 地に「古代都市 ルミナス」の 遺跡が ある。', 'そこには 死してなお 都を まもる 古代王ゼルグが ねむっておる。',
               '王冠が 光ったら いかずちが ふる。青い 輪から すぐ はなれるのじゃ！'],
         start=['function tsumiki:map/give/ancient'],
         check=['execute if score @s tk.zerg matches 1.. run function tsumiki:quest/ready'],
         done=['……王の 魂は しずまったか。おぬしは まことの 勇者じゃ。', 'この 古代の 王冠を うけとってくれ。'],
         reward=['give @s minecraft:netherite_ingot 1',
                 'give @s minecraft:golden_helmet[custom_name={text:"古代王の冠",color:"aqua",italic:false},enchantments={"minecraft:protection":4,"minecraft:unbreaking":3},unbreakable={}] 1']),
    dict(name='こおりの女王セリシアをたおそう', exp=350,
         desc=['北の 雪国に「こおりの城」が ある。女王セリシアが 永遠の 冬を まねいておる。',
               'ふぶきの あとには つららが ふる。白い 輪から はなれるのじゃ。'],
         start=['function tsumiki:map/give/icecastle'],
         check=['execute if score @s tk.ice matches 1.. run function tsumiki:quest/ready'],
         done=['雪どけの 知らせが とどいたぞ！ さすがじゃ。'],
         reward=['give @s minecraft:diamond 4']),
    dict(name='ファラオ アンクをしずめよう', exp=400,
         desc=['砂漠の「大ピラミッド」には、ファラオの 亡霊が ねむっておる。', 'すなあらしと のろいに 気をつけよ。ミイラの 手下も おるぞ。'],
         start=['function tsumiki:map/give/pyramid'],
         check=['execute if score @s tk.phar matches 1.. run function tsumiki:quest/ready'],
         done=['王の 魂は しずまったようじゃ。砂漠にも 平和が もどろう。'],
         reward=['give @s minecraft:gold_block 6']),
    dict(name='てんくうの塔の かぜの王をたおそう', exp=450,
         desc=['雲を つきぬける「てんくうの塔」の 屋上に、かぜの王 テンペストが おる。',
               '9階まで はしごで のぼるのじゃ。たつまきに まきあげられたら 落ちないようにな。'],
         start=['function tsumiki:map/give/tower'],
         check=['execute if score @s tk.wind matches 1.. run function tsumiki:quest/ready'],
         done=['空まで 制したか！ もう おぬしに 行けぬ 場所は ないのう。'],
         reward=['give @s minecraft:netherite_ingot 1']),
    dict(name='村人を3人まねこう', exp=150,
         desc=['村を にぎやかに したいのう。', 'わしの まわり（32ブロック以内）に 村人を 3人 住まわせてくれんか。',
               '（ゾンビ村人を 治したり、村から 連れてきたり しよう）'],
         check=['execute store result score #t tk.tmp at @e[type=minecraft:villager,tag=tk.npc,limit=1] if entity @e[type=minecraft:villager,tag=!tk.npc,distance=..32]',
                'execute if score #t tk.tmp matches 3.. run function tsumiki:quest/ready'],
         done=['ここは もう りっぱな 村じゃ！ ほんとうに ありがとう、ビルダーよ。', 'これは 村からの お礼じゃ。'],
         reward=['give @s minecraft:emerald 16', 'give @s minecraft:golden_apple 2']),
]
QN = len(Q)

for i, q in enumerate(Q):
    title = [f'tellraw @s {j([{"text": "▶ クエスト：", "color": "yellow"}, {"text": q["name"], "color": "yellow", "bold": True}])}']
    fn(f'quest/desc/{i}', elder(*q['desc']) + title)
    fn(f'quest/start/{i}', [f'function tsumiki:quest/desc/{i}'] + q.get('start', []))
    fn(f'quest/check/{i}', q['check'] or ['return 0'])
    nxt = [f'function tsumiki:quest/start/{i + 1}'] if i + 1 < QN else elder(
        'これからは 村を 思うままに 広げておくれ。わしは いつでも ここに おるぞ。') + [
        info('★ すべての クエストを 達成した！ おめでとう！', 'gold')]
    fn(f'quest/done/{i}', elder(*q['done']) + q['reward'] + [
        f'scoreboard players add @s tk.gain {q["exp"]}',
        info(f'{q["exp"]} の けいけんちを もらった。', 'green'),
        f'scoreboard players set @s tk.q {i + 1}',
        'playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1'] + nxt)
    name_line = [{'text': ' クエスト　', 'color': 'gray'}, {'text': q['name'], 'color': 'yellow'}]
    prog = []
    if 'prog' in q:
        kind, goal = q['prog']
        if kind == 'logs':
            prog = ['execute store result score #t tk.tmp if items entity @s container.* #minecraft:logs']
        else:
            prog = ['scoreboard players operation #t tk.tmp = @s tk.kills',
                    'scoreboard players operation #t tk.tmp -= @s tk.base']
        prog.append(f'tellraw @s {j([{"text": " すすみぐあい　", "color": "gray"}, {"score": {"name": "#t", "objective": "tk.tmp"}}, {"text": f" / {goal}"}])}')
    fn(f'quest/name/{i}', [f'tellraw @s {j(name_line)}'] + prog)


def dispatch(prefix, extra_after=None):
    return [f'execute if score @s tk.q matches {i} run return run function tsumiki:{prefix}/{i}' for i in range(QN)]


fn('quest/check', ['execute if score @s tk.q matches 7..8 run return 0'] + dispatch('quest/check'))
fn('quest/report', ['scoreboard players set @s tk.ready 0'] + dispatch('quest/done'))
fn('quest/desc', dispatch('quest/desc'))
fn('quest/name', dispatch('quest/name') + [
    f'tellraw @s {j([{"text": " クエスト　", "color": "gray"}, {"text": "すべて達成！", "color": "gold"}])}'])
fn('quest/ready', [
    'scoreboard players set @s tk.ready 1',
    'title @s times 10 60 20',
    f'title @s subtitle {j({"text": "村長ポルカに 報告しよう", "color": "white"})}',
    f'title @s title {j({"text": "クエスト達成！", "color": "gold", "bold": True})}',
    'playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.2'])

# ---------------------------------------------------------------- 部屋判定（とびら・明かりを近くでさがす）
def near(tag):
    out = []
    for dy in (0, 1, -1, 2):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                out.append(f'execute if block ~{dx} ~{dy} ~{dz} {tag} run return 1')
    return out + ['return 0']


fn('room/door', near('#minecraft:doors'))
fn('room/light', near('#tsumiki:lights'))

# ---------------------------------------------------------------- load / tick / loop
objs = [
    ('tk.lv', 'dummy', {'text': 'レベル', 'color': 'gold'}), ('tk.exp', 'dummy', None), ('tk.need', 'dummy', None),
    ('tk.gain', 'dummy', None), ('tk.q', 'dummy', None), ('tk.ready', 'dummy', None), ('tk.intro', 'dummy', None),
    ('tk.base', 'dummy', None), ('tk.tmp', 'dummy', None), ('tk.const', 'dummy', None), ('tk.flag', 'dummy', None),
    ('tk.t', 'dummy', None),
    ('tk.kills', 'minecraft.custom:minecraft.mob_kills', None),
    ('tk.sleep', 'minecraft.custom:minecraft.sleep_in_bed', None),
    ('tk.bench', 'minecraft.used:minecraft.crafting_table', None),
    ('tk.death', 'deathCount', None), ('tk.status', 'trigger', None), ('tk.help', 'trigger', None)]
load = []
for name, crit, disp in objs:
    load.append(f'scoreboard objectives add {name} {crit}' + (f' {j(disp)}' if disp else ''))
for mob in KILL_EXP:
    load.append(f'scoreboard objectives add tk.k.{mob} minecraft.killed:minecraft.{mob}')
for c in CONSTS:
    load.append(f'scoreboard players set #{c} tk.const {c}')
load += [
    'scoreboard objectives setdisplay sidebar tk.lv',
    f'bossbar add tsumiki:golem {j({"text": "しじまのゴーレム", "color": "dark_purple"})}',
    'bossbar set tsumiki:golem color purple',
    'bossbar set tsumiki:golem style notched_10',
    'bossbar set tsumiki:golem max 220',
    'schedule function tsumiki:loop 10t replace',
    f'tellraw @a {j([{"text": "[つみきの勇者] ", "color": "gold"}, {"text": "データパックを 読みこみました。", "color": "white"}, {"text": " /trigger tk.help", "color": "aqua", "click_event": {"action": "run_command", "command": "/trigger tk.help"}}, {"text": " で あそびかた", "color": "white"}])}']
fn('load', load)

fn('tick', ['execute as @e[type=minecraft:zombie,tag=tk.golem] at @s run function tsumiki:boss/tick'])

fn('loop', [
    'schedule function tsumiki:loop 10t replace',
    'execute as @a[tag=!tk.init] at @s run function tsumiki:player/init',
    'function tsumiki:exp/kills',
    'execute as @a[scores={tk.gain=1..}] at @s run function tsumiki:exp/gain',
    'execute as @e[type=minecraft:player,scores={tk.death=1..}] run function tsumiki:player/respawn',
    'scoreboard players enable @a tk.status',
    'scoreboard players enable @a tk.help',
    'execute as @a[scores={tk.status=1..}] run function tsumiki:player/status',
    'execute as @a[scores={tk.help=1..}] run function tsumiki:player/help',
    'execute as @a[scores={tk.intro=1,tk.ready=0}] at @s run function tsumiki:quest/check',
    'execute as @e[type=minecraft:slime,tag=!tk.seen] run function tsumiki:mob/slime',
    'execute at @e[type=minecraft:villager,tag=tk.npc] if entity @a[distance=..48,scores={tk.ready=1}] run particle minecraft:happy_villager ~ ~2.4 ~ 0.25 0.2 0.25 0 4',
    'execute at @e[type=minecraft:villager,tag=tk.npc] if entity @a[distance=..48,scores={tk.intro=0}] run particle minecraft:happy_villager ~ ~2.4 ~ 0.25 0.2 0.25 0 4',
    'function tsumiki:boss/bar'])

# ---------------------------------------------------------------- プレイヤー
fn('player/init', [
    'tag @s add tk.init',
    'scoreboard players set @s tk.lv 1', 'scoreboard players set @s tk.exp 0', 'scoreboard players set @s tk.gain 0',
    'scoreboard players set @s tk.q 0', 'scoreboard players set @s tk.ready 0', 'scoreboard players set @s tk.intro 0',
    'scoreboard players set @s tk.base 0', 'scoreboard players set @s tk.death 0',
    'function tsumiki:exp/apply',
    'execute unless score #elder tk.flag matches 1 run function tsumiki:npc/spawn',
    f'tellraw @s {j([{"text": "[つみきの勇者] ", "color": "gold"}, {"text": "近くの 村長ポルカに 右クリックで 話しかけよう！", "color": "white"}])}'])
fn('player/respawn', ['scoreboard players set @s tk.death 0', 'function tsumiki:exp/apply'])
line = j({'text': '━━━━━━━━━━━━━━━━', 'color': 'gold'})
fn('player/status', [
    'scoreboard players set @s tk.status 0',
    'function tsumiki:exp/need',
    f'tellraw @s {j({"text": "━━━━━━ つよさ ━━━━━━", "color": "gold"})}',
    f'tellraw @s {j([{"text": " なまえ　", "color": "gray"}, {"selector": "@s"}])}',
    f'tellraw @s {j([{"text": " レベル　", "color": "gray"}, {"score": {"name": "@s", "objective": "tk.lv"}}])}',
    f'tellraw @s {j([{"text": " けいけんち　", "color": "gray"}, {"score": {"name": "@s", "objective": "tk.exp"}}, {"text": " / "}, {"score": {"name": "@s", "objective": "tk.need"}}])}',
    'execute store result score #t tk.tmp run scoreboard players get @s tk.lv',
    'scoreboard players remove #t tk.tmp 1',
    f'tellraw @s {j([{"text": " レベルボーナス　", "color": "gray"}, {"text": "最大HP +"}, {"score": {"name": "#t", "objective": "tk.tmp"}}, {"text": "（ハート半分×レベル）・攻撃力アップ"}])}',
    'function tsumiki:quest/name',
    f'tellraw @s {line}'])
fn('player/help', [
    'scoreboard players set @s tk.help 0',
    f'tellraw @s {j({"text": "━━━━ つみきの勇者 あそびかた ━━━━", "color": "gold"})}',
    info('・村長ポルカに 右クリックで 話しかけると クエストが もらえる'),
    info('・クエストを 達成したら 村長に 報告すると ごほうびと けいけんち'),
    info('・魔物を たおすと けいけんち。レベルが 上がると 最大HPと 攻撃力が 上がる'),
    info('・まれに 光る「きんいろぷるキューブ」が いる。たおすと 大量の けいけんち！'),
    f'tellraw @s {j([{"text": "・つよさを見る： ", "color": "aqua"}, {"text": "[/trigger tk.status]", "color": "yellow", "click_event": {"action": "run_command", "command": "/trigger tk.status"}}])}',
    info('・村長が いなくなったら（OP）/function tsumiki:elder_here', 'gray'),
    f'tellraw @s {line}'])

# ---------------------------------------------------------------- けいけんち・レベル
kills = []
for mob, v in KILL_EXP.items():
    s = f'@a[scores={{tk.k.{mob}=1..}}]'
    kills += [f'execute as {s} run scoreboard players operation @s tk.k.{mob} *= #{v} tk.const',
              f'execute as {s} run scoreboard players operation @s tk.gain += @s tk.k.{mob}',
              f'execute as {s} run scoreboard players set @s tk.k.{mob} 0']
fn('exp/kills', kills)
fn('exp/gain', [
    'scoreboard players operation @s tk.exp += @s tk.gain',
    f'title @s actionbar {j([{"text": "+", "color": "green"}, {"score": {"name": "@s", "objective": "tk.gain"}, "color": "green"}, {"text": " けいけんち", "color": "green"}])}',
    'playsound minecraft:entity.experience_orb.pickup player @s ~ ~ ~ 0.4 1.4',
    'scoreboard players set @s tk.gain 0',
    'function tsumiki:exp/check'])
fn('exp/need', [  # つぎのレベルまで = 4*Lv^2 + 6*Lv
    'scoreboard players operation @s tk.need = @s tk.lv',
    'scoreboard players operation @s tk.need *= @s tk.lv',
    'scoreboard players operation @s tk.need *= #4 tk.const',
    'scoreboard players operation #t tk.tmp = @s tk.lv',
    'scoreboard players operation #t tk.tmp *= #6 tk.const',
    'scoreboard players operation @s tk.need += #t tk.tmp'])
fn('exp/check', [
    'execute if score @s tk.lv matches 50.. run return 0',
    'function tsumiki:exp/need',
    'execute if score @s tk.exp >= @s tk.need run function tsumiki:exp/levelup'])
lvl = {'score': {'name': '@s', 'objective': 'tk.lv'}}
fn('exp/levelup', [
    'scoreboard players operation @s tk.exp -= @s tk.need',
    'scoreboard players add @s tk.lv 1',
    'function tsumiki:exp/apply',
    'effect give @s minecraft:instant_health 1 4 true',
    'title @s times 5 40 15',
    f'title @s subtitle {j([{"text": "レベル "}, lvl, {"text": " に 上がった！"}])}',
    f'title @s title {j({"text": "レベルアップ！", "color": "gold", "bold": True})}',
    f'tellraw @a {j([{"selector": "@s", "color": "yellow"}, {"text": " は レベル "}, lvl, {"text": " に 上がった！"}])}',
    'playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.2',
    'particle minecraft:totem_of_undying ~ ~1 ~ 0.4 0.8 0.4 0.3 40',
    'function tsumiki:exp/check'])
fn('exp/apply', [
    'scoreboard players operation #h tk.tmp = @s tk.lv',
    'scoreboard players remove #h tk.tmp 1',
    'execute store result storage tsumiki:tmp a.hp int 1 run scoreboard players get #h tk.tmp',
    'execute store result storage tsumiki:tmp a.atk double 0.2 run scoreboard players get #h tk.tmp',
    'attribute @s minecraft:max_health modifier remove tsumiki:level_hp',
    'attribute @s minecraft:attack_damage modifier remove tsumiki:level_atk',
    'function tsumiki:exp/apply_m with storage tsumiki:tmp a'])
fn('exp/apply_m', [
    '$attribute @s minecraft:max_health modifier add tsumiki:level_hp $(hp) add_value',
    '$attribute @s minecraft:attack_damage modifier add tsumiki:level_atk $(atk) add_value'])

# ---------------------------------------------------------------- 村長
fn('npc/spawn', [
    'scoreboard players set #elder tk.flag 1',
    'execute positioned ^ ^ ^3 align xz positioned ~0.5 ~ ~0.5 run function tsumiki:npc/place'])
fn('npc/place', [
    'kill @e[tag=tk.elder]',
    'summon minecraft:villager ~ ~ ~ {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,'
    'CustomName:{text:"村長ポルカ",color:"gold",bold:true},Tags:["tk.elder","tk.npc"]}',
    'summon minecraft:interaction ~ ~ ~ {width:1.0f,height:2.2f,response:1b,Tags:["tk.elder","tk.talk"]}',
    'execute as @e[type=minecraft:villager,tag=tk.npc,distance=..1] at @s run tp @s ~ ~ ~ facing entity @p',
    'particle minecraft:happy_villager ~ ~1 ~ 0.4 0.8 0.4 0 20',
    'playsound minecraft:entity.villager.celebrate neutral @a ~ ~ ~ 1 1'])
fn('elder_here', ['execute at @s run function tsumiki:npc/spawn',
                  info('村長ポルカを 目の前に よびました。', 'green')])
fn('elder/talk', [
    'advancement revoke @s only tsumiki:talk',
    'execute unless entity @s[tag=tk.init] run function tsumiki:player/init',
    'playsound minecraft:entity.villager.ambient neutral @s ~ ~ ~ 1 0.8',
    'execute if score @s tk.intro matches 0 run return run function tsumiki:elder/intro',
    'execute if score @s tk.ready matches 1 run return run function tsumiki:quest/report',
    'function tsumiki:elder/remind'])
fn('elder/intro', elder(
    'おお……目を さましたか、旅の人よ。',
    'ここは かつて にぎやかだった ハラッパ村じゃ。',
    '「しじまのゴーレム」が あばれ、村は こわされ 人々も ちりぢりに なってしもうた。',
    'じゃが おぬしの手には ものを「つくる力」が やどっておる。',
    'ブロックを 積みあげ、この村を もう一度 よみがえらせてくれんか。') + [
    'scoreboard players set @s tk.intro 1', 'function tsumiki:quest/start/0'])
fn('elder/remind', [
    f'execute if score @s tk.q matches {QN}.. run return run tellraw @s {j([ELDER, {"text": "村が どんどん にぎやかに なっていくのう。", "color": "white"}])}',
    *elder('こまったことが あれば いつでも 来るのじゃぞ。'),
    'function tsumiki:quest/desc',
    'execute if score @s tk.q matches 7 unless entity @e[type=minecraft:zombie,tag=tk.golem] run function tsumiki:boss/summon'])

# ---------------------------------------------------------------- きんいろぷるキューブ
fn('mob/slime', [
    'tag @s add tk.seen',
    'execute if data entity @s {Size:0} if predicate tsumiki:chance_gold run function tsumiki:mob/gold'])
fn('mob/gold', [
    'tag @s add tk.gold',
    'data merge entity @s {CustomName:{text:"きんいろぷるキューブ",color:"gold",bold:true},CustomNameVisible:1b,Glowing:1b,PersistenceRequired:1b}',
    'effect give @s minecraft:speed infinite 2 true'])
fn('mob/gold_killed', [
    'advancement revoke @s only tsumiki:gold_kill',
    'scoreboard players add @s tk.gain 120',
    'give @s minecraft:gold_ingot 3',
    f'tellraw @s {j({"text": "きんいろぷるキューブを たおした！ けいけんちが たくさん 入った！", "color": "gold"})}',
    'playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1.5'])

# ---------------------------------------------------------------- ボス
fn('boss/summon', [
    'execute if entity @e[type=minecraft:zombie,tag=tk.golem] run return 0',
    'execute at @e[type=minecraft:villager,tag=tk.npc,limit=1] positioned ~24 ~ ~ positioned over motion_blocking_no_leaves run return run function tsumiki:boss/summon_here',
    'execute at @s positioned ~20 ~ ~ positioned over motion_blocking_no_leaves run function tsumiki:boss/summon_here'])
fn('boss/summon_here', [
    'summon minecraft:zombie ~ ~ ~ {PersistenceRequired:1b,CanPickUpLoot:0b,IsBaby:0b,CustomNameVisible:1b,'
    'CustomName:{text:"しじまのゴーレム",color:"dark_purple",bold:true},Tags:["tk.golem","tk.seen"],Health:220f,'
    'attributes:[{id:"minecraft:max_health",base:220d},{id:"minecraft:scale",base:2.5d},'
    '{id:"minecraft:attack_damage",base:8d},{id:"minecraft:knockback_resistance",base:1d},'
    '{id:"minecraft:movement_speed",base:0.24d},{id:"minecraft:follow_range",base:48d},'
    '{id:"minecraft:armor",base:4d},{id:"minecraft:spawn_reinforcements",base:0d}],'
    'equipment:{head:{id:"minecraft:mossy_stone_bricks",count:1}},drop_chances:{head:0.0f}}',
    'particle minecraft:large_smoke ~ ~2 ~ 1.5 2 1.5 0.05 150 force',
    'playsound minecraft:entity.wither.spawn hostile @a[distance=..80] ~ ~ ~ 0.6 0.6',
    f'tellraw @a[distance=..80] {j({"text": "地ひびきとともに しじまのゴーレムが 目をさました！（東の方角）", "color": "dark_purple", "bold": True})}'])
fn('boss/tick', [
    'scoreboard players add @s tk.t 1',
    'execute if score @s tk.t matches 100 run function tsumiki:boss/warn',
    'execute if score @s tk.t matches 100..129 run particle minecraft:dust{color:[1.0,0.1,0.1],scale:2.0} ~ ~0.2 ~ 2.6 0 2.6 0 30 force @a[distance=..48]',
    'execute if score @s tk.t matches 130.. run function tsumiki:boss/slam'])
fn('boss/warn', [
    'effect give @s minecraft:slowness 2 4 true',
    f'tellraw @a[distance=..32] {j({"text": "ゴーレムが こぶしを ふりあげた！ ジャンプで かわせ！", "color": "red"})}',
    'playsound minecraft:entity.iron_golem.attack hostile @a[distance=..32] ~ ~ ~ 1 0.5'])
fn('boss/slam', [
    'scoreboard players set @s tk.t 0',
    'particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force',
    'particle minecraft:block{block_state:{id:"minecraft:stone"}} ~ ~0.2 ~ 2.6 0.1 2.6 0 120 force',
    'playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1 0.6',
    'execute as @a[distance=..5.5,gamemode=!spectator,gamemode=!creative] at @s unless block ~ ~-0.3 ~ #minecraft:air run damage @s 10 minecraft:mob_attack by @e[type=minecraft:zombie,tag=tk.golem,limit=1,sort=nearest]',
    'execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health',
    'execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..80 run function tsumiki:boss/angry'])
fn('boss/angry', [
    'tag @s add tk.angry',
    'effect give @s minecraft:speed infinite 0 true',
    'effect give @s minecraft:strength infinite 0 true',
    f'tellraw @a[distance=..48] {j({"text": "ゴーレムの 目が 赤く 光った！ 攻撃が はげしくなる！", "color": "red", "bold": True})}'])
fn('boss/bar', [
    'execute unless entity @e[type=minecraft:zombie,tag=tk.golem] run return run bossbar set tsumiki:golem visible false',
    'execute as @e[type=minecraft:zombie,tag=tk.golem,limit=1] at @s run function tsumiki:boss/bar_here'])
fn('boss/bar_here', [
    'bossbar set tsumiki:golem visible true',
    'bossbar set tsumiki:golem players @a[distance=..48]',
    'execute store result bossbar tsumiki:golem value run data get entity @s Health'])
fn('boss/killed', [
    'advancement revoke @s only tsumiki:golem_kill',
    f'tellraw @a {j([{"selector": "@s", "color": "yellow"}, {"text": " は しじまのゴーレムを たおした！", "color": "gold", "bold": True}])}',
    'give @s minecraft:heart_of_the_sea[custom_name={text:"ゴーレムの核",color:"light_purple",italic:false}] 1',
    'execute as @a[scores={tk.q=7,tk.ready=0}] at @s run function tsumiki:quest/ready',
    'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1'])

# ---------------------------------------------------------------- 管理
fn('reset_me', ['tag @s remove tk.init', 'advancement revoke @s only tsumiki:visit_town', info('あなたの つみきの勇者の データを はじめから にしました。', 'yellow')])
fn('uninstall', [
    'kill @e[tag=tk.elder]', 'kill @e[tag=tk.golem]', 'bossbar remove tsumiki:golem',
    'schedule clear tsumiki:loop',
    'execute as @a run attribute @s minecraft:max_health modifier remove tsumiki:level_hp',
    'execute as @a run attribute @s minecraft:attack_damage modifier remove tsumiki:level_atk',
    'tag @a remove tk.init'] + [f'scoreboard objectives remove {o[0]}' for o in objs] + [
    f'scoreboard objectives remove tk.k.{m}' for m in KILL_EXP] + [
    'tellraw @s {"text":"つみきの勇者を 片づけました。datapack disable で 無効にしてください。","color":"yellow"}'])

exec(open(os.path.join(ROOT, 'gen_rpg.py'), encoding='utf-8').read())
exec(open(os.path.join(ROOT, 'gen_world.py'), encoding='utf-8').read())
exec(open(os.path.join(ROOT, 'gen_more.py'), encoding='utf-8').read())

# ---------------------------------------------------------------- 書き出し
if os.path.exists(OUT):
    shutil.rmtree(OUT)
for path, body in files.items():
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(body)
for path, body in bins.items():  # 構造物（.nbt）
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(body)
files.update(bins)
zp = os.path.join(ROOT, 'tsumiki-quest.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for path in sorted(files):
        z.write(os.path.join(OUT, path), path)
print(f'{len(files)} files -> {OUT}\n{zp}')
