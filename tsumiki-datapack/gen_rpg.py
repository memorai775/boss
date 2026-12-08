# gen.py から読みこまれる拡張：役職・魔法・派手な敵（エリート・飛竜）・竜のボス
# （gen.py の関数 fn / data / j / elder / info と、files・Q・objs などをそのまま使う）


def addto(name, lines):
    key = f'data/{NS}/function/{name}.mcfunction'
    files[key] = files[key] + '\n'.join(lines) + '\n'


CASTER = '@a[tag=tk.caster,limit=1]'
ENEMY = '@e[type=#tsumiki:enemies'

# ---------------------------------------------------------------- タグ
data(f'data/{NS}/tags/entity_type/enemies.json', {'values': opt(
    [f'minecraft:{m}' for m in KILL_EXP if m not in ('ender_dragon', 'wither')] + ['minecraft:phantom'])})
data(f'data/{NS}/tags/block/passable.json', {'values': opt(['#minecraft:replaceable', '#minecraft:air', 'minecraft:water', 'minecraft:light'])})
data(f'data/{NS}/predicate/sky.json', {'type': 'minecraft:location_check', 'predicate': {'can_see_sky': True}})
kill_adv('elite_kill', 'tk.elite', 'mob/elite_killed')
kill_adv('dragon_kill', 'tk.dragon', 'dragon/killed')

# ---------------------------------------------------------------- 役職
JOBS = {
    1: dict(name='せんし', color='red', mp=30, icon='minecraft:iron_sword',
            text='HPと 攻撃力と 守りが 高い。わざ：かいてん斬り・おたけび・だいちわり',
            attrs=[('max_health', 'job_hp', 6), ('attack_damage', 'job_atk', 2), ('armor', 'job_armor', 3),
                   ('knockback_resistance', 'job_kb', 0.3)]),
    2: dict(name='まほうつかい', color='light_purple', mp=50, icon='minecraft:blaze_rod',
            text='体は よわいが 強力な 攻撃まほう。まほう：ほのおの矢・いかずちの槍・りゅうせいぐん',
            attrs=[('max_health', 'job_hp', -2)]),
    3: dict(name='そうりょ', color='aqua', mp=45, icon='minecraft:totem_of_undying',
            text='仲間を いやし 守る。まほう：いやしの光・まもりの祈り・ひかりの柱',
            attrs=[('max_health', 'job_hp', 2), ('armor', 'job_armor', 1)]),
    4: dict(name='かりゅうど', color='green', mp=35, icon='minecraft:bow',
            text='すばやく 遠くを ねらう。わざ：つらぬきの矢・かぜのステップ・やのあめ',
            attrs=[('movement_speed', 'job_speed', 0.02), ('attack_speed', 'job_aspd', 0.5)]),
    5: dict(name='まものつかい', color='dark_green', mp=40, icon='minecraft:lead',
            text='けものを よび 仲間に して たたかう。わざ：おおかみよび・ゴーレムよび・けものの大行進',
            attrs=[('max_health', 'job_hp', 2)]),
    6: dict(name='とうぞく', color='gray', mp=35, icon='minecraft:golden_sword',
            text='かげから すばやく おそう。わざ：かげぬい・すがたけし・ぬすむ',
            attrs=[('movement_speed', 'job_speed', 0.03), ('attack_speed', 'job_aspd', 0.8)]),
    7: dict(name='りゅうきし', color='dark_red', mp=40, icon='minecraft:dragon_head',
            text='竜の 力を やどした 騎士。わざ：りゅうのいぶき・ドラゴンダイブ・ほのおのたつまき',
            attrs=[('max_health', 'job_hp', 4), ('attack_damage', 'job_atk', 1), ('armor', 'job_armor', 2)]),
}
SP = [  # id, 役職, 習得Lv, 名前, MP, 待ち(tick), 見た目, 色
    ('fire', 2, 1, 'ほのおの矢', 5, 10, 'minecraft:blaze_rod', 'red'),
    ('thunder', 2, 5, 'いかずちの槍', 12, 24, 'minecraft:lightning_rod', 'yellow'),
    ('meteor', 2, 12, 'りゅうせいぐん', 28, 60, 'minecraft:fire_charge', 'gold'),
    ('heal', 3, 1, 'いやしの光', 6, 20, 'minecraft:glow_berries', 'green'),
    ('guard', 3, 5, 'まもりの祈り', 12, 60, 'minecraft:totem_of_undying', 'aqua'),
    ('holy', 3, 12, 'ひかりの柱', 24, 40, 'minecraft:end_rod', 'white'),
    ('spin', 1, 1, 'かいてん斬り', 6, 16, 'minecraft:breeze_rod', 'red'),
    ('warcry', 1, 5, 'おたけび', 10, 60, 'minecraft:goat_horn', 'gold'),
    ('quake', 1, 12, 'だいちわり', 20, 40, 'minecraft:heavy_core', 'dark_red'),
    ('pierce', 4, 1, 'つらぬきの矢', 5, 8, 'minecraft:spectral_arrow', 'green'),
    ('wind', 4, 5, 'かぜのステップ', 8, 40, 'minecraft:feather', 'white'),
    ('rain', 4, 12, 'やのあめ', 22, 50, 'minecraft:arrow', 'yellow'),
    ('wolves', 5, 1, 'おおかみよび', 8, 60, 'minecraft:bone', 'green'),
    ('golem', 5, 5, 'ゴーレムよび', 16, 200, 'minecraft:iron_block', 'white'),
    ('stampede', 5, 12, 'けものの大行進', 26, 160, 'minecraft:leather', 'gold'),
    ('shadow', 6, 1, 'かげぬい', 5, 20, 'minecraft:ender_pearl', 'dark_purple'),
    ('vanish', 6, 5, 'すがたけし', 12, 200, 'minecraft:phantom_membrane', 'gray'),
    ('steal', 6, 12, 'ぬすむ', 14, 60, 'minecraft:gold_nugget', 'gold'),
    ('dbreath', 7, 1, 'りゅうのいぶき', 6, 16, 'minecraft:magma_cream', 'red'),
    ('dive', 7, 5, 'ドラゴンダイブ', 12, 40, 'minecraft:elytra', 'dark_red'),
    ('tornado', 7, 12, 'ほのおのたつまき', 26, 120, 'minecraft:blaze_powder', 'gold'),
]


def spell_item(sid, job, lv, name, mp, cd, model, color):
    jn = JOBS[job]['name']
    return (f'minecraft:carrot_on_a_stick[item_model="{model}",'
            f'custom_name={{text:"{name}",color:"{color}",bold:true,italic:false}},'
            f'lore=[{{text:"{jn}の わざ ・ MP {mp}",color:"gray",italic:false}},{{text:"手に持って 右クリックで 発動",color:"dark_gray",italic:false}}],'
            f'custom_data={{tk_spell:1b,id:"{sid}"}},enchantment_glint_override=true,unbreakable={{}}]')


for n, J in JOBS.items():
    fn(f'job/attr/{n}', [f'attribute @s minecraft:{a} modifier add tsumiki:{i} {v} add_value' for a, i, v in J['attrs']] +
       [f'scoreboard players set @s tk.mpmax {J["mp"]}'])
    gives, unlock = [], []
    for sp in SP:
        if sp[1] != n:
            continue
        gives.append(f'execute if score @s tk.lv matches {sp[2]}.. run give @s {spell_item(*sp)}')
        if sp[2] > 1:
            unlock += [f'execute if score @s tk.lv matches {sp[2]} run give @s {spell_item(*sp)}',
                       f'execute if score @s tk.lv matches {sp[2]} run tellraw @s {j([{"text": "★ あたらしい わざ「", "color": "gold"}, {"text": sp[3], "color": sp[7], "bold": True}, {"text": "」を おぼえた！", "color": "gold"}])}']
    fn(f'job/give/{n}', gives)
    fn(f'job/unlock/{n}', unlock or ['return 0'])
    fn(f'job/name/{n}', [f'tellraw @s {j([{"text": " 役職　", "color": "gray"}, {"text": J["name"], "color": J["color"], "bold": True}])}'])
    fn(f'job/chosen/{n}', [
        f'title @s subtitle {j({"text": J["text"].split("。")[0], "color": "white"})}',
        f'title @s title {j({"text": J["name"], "color": J["color"], "bold": True})}',
        f'tellraw @a {j([{"selector": "@s", "color": "yellow"}, {"text": " は "}, {"text": J["name"], "color": J["color"], "bold": True}, {"text": " に なった！"}])}',
        info(J['text'], 'gray')])

jd = lambda pre: [f'execute if score @s tk.job matches {n} run function tsumiki:{pre}/{n}' for n in JOBS]
ALLMODS = sorted({i for J in JOBS.values() for _, i, _ in J['attrs']})
ATTR_OF = {i: a for J in JOBS.values() for a, i, _ in J['attrs']}
fn('job/apply', [f'attribute @s minecraft:{ATTR_OF[i]} modifier remove tsumiki:{i}' for i in ALLMODS] +
   ['scoreboard players set @s tk.mpmax 0'] + jd('job/attr') + [
    'scoreboard players operation #t tk.tmp = @s tk.lv', 'scoreboard players operation #t tk.tmp *= #2 tk.const',
    'execute if score @s tk.job matches 1.. run scoreboard players operation @s tk.mpmax += #t tk.tmp'])
fn('job/select', [
    f'execute unless score @s tk.jobsel matches 1..{len(JOBS)} run return run scoreboard players set @s tk.jobsel 0',
    'execute if score @s tk.job = @s tk.jobsel run return run scoreboard players set @s tk.jobsel 0',
    'scoreboard players operation @s tk.job = @s tk.jobsel', 'scoreboard players set @s tk.jobsel 0',
    'clear @s *[custom_data~{tk_spell:1b}]',
    'function tsumiki:job/apply'] + jd('job/give') + [
    'scoreboard players operation @s tk.mp = @s tk.mpmax',
    'title @s times 10 50 20'] + jd('job/chosen') + [
    'particle minecraft:totem_of_undying ~ ~1 ~ 0.5 1 0.5 0.5 80',
    'particle minecraft:end_rod ~ ~1 ~ 0.3 1.2 0.3 0.1 40',
    'playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.2',
    'playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 0.8'])
fn('job/unlock', jd('job/unlock'))
fn('job/name', jd('job/name') + [
    f'execute unless score @s tk.job matches 1.. run tellraw @s {j([{"text": " 役職　", "color": "gray"}, {"text": "まだ ない（村長に 話しかけよう）"}])}'])
fn('job/menu', ['scoreboard players set @s tk.menu 0', 'dialog show @s tsumiki:job'])

data(f'data/{NS}/dialog/job.json', {
    'type': 'minecraft:multi_action',
    'title': {'text': '役職を えらぶ', 'color': 'gold', 'bold': True},
    'body': [{'type': 'minecraft:plain_message', 'width': 320,
              'contents': {'text': '村長ポルカ「おぬしは どの道を ゆく？ 役職は あとからでも かえられるぞ。」'}}] + [
        {'type': 'minecraft:item', 'item': {'id': J['icon']}, 'show_decorations': False,
         'description': {'contents': [{'text': J['name'] + '　', 'color': J['color'], 'bold': True}, {'text': J['text'], 'color': 'white'}], 'width': 300}}
        for J in JOBS.values()],
    'actions': [{'label': {'text': J['name'], 'color': J['color'], 'bold': True},
                 'tooltip': {'text': J['text']},
                 'action': {'type': 'minecraft:run_command', 'command': f'/trigger tk.jobsel set {n}'}} for n, J in JOBS.items()],
    'columns': 2,
    'exit_action': {'label': {'text': 'あとで えらぶ'}}})

job_links = [{'text': '　'}] + [x for n, J in JOBS.items() for x in (
    {'text': f'[{J["name"]}]', 'color': J['color'], 'bold': True,
     'click_event': {'action': 'run_command', 'command': f'/trigger tk.jobsel set {n}'},
     'hover_event': {'action': 'show_text', 'value': J['text']}}, {'text': ' '})]
fn('job/ask', elder('さて、おぬしには 役職を えらんでもらおう。') + [
    f'tellraw @s {j(job_links)}', 'function tsumiki:job/menu'])

# ---------------------------------------------------------------- まほう：発動
use = ['scoreboard players set @s tk.use 0',
       'execute unless items entity @s weapon.mainhand *[custom_data~{tk_spell:1b}] run return 0',
       'tag @s add tk.caster']
for sid, job, lv, name, mp, cd, model, color in SP:
    use.append(f'execute if items entity @s weapon.mainhand *[custom_data~{{id:"{sid}"}}] run function tsumiki:magic/try '
               f'{{id:"{sid}",mp:{mp},cd:{cd},job:{job},jn:"{JOBS[job]["name"]}",name:"{name}",color:"{color}"}}')
use.append('tag @s remove tk.caster')
fn('magic/use', use)
fn('magic/try', [
    '$execute unless score @s tk.job matches $(job) run return run title @s actionbar {"text":"この わざは $(jn) にしか 使えない","color":"gray"}',
    'execute if score @s tk.cd matches 1.. run return run title @s actionbar {"text":"まだ つかえない……","color":"gray"}',
    '$scoreboard players set #need tk.tmp $(mp)',
    'execute if score @s tk.mp < #need tk.tmp run return run title @s actionbar {"text":"MPが たりない！","color":"red"}',
    'scoreboard players operation @s tk.mp -= #need tk.tmp',
    '$scoreboard players set @s tk.cd $(cd)',
    '$tellraw @a[distance=..24] [{"selector":"@s","color":"yellow"},{"text":" は "},{"text":"$(name)","color":"$(color)","bold":true},{"text":" を はなった！"}]',
    '$function tsumiki:magic/s/$(id)',
    'function tsumiki:magic/mpbar'])
fn('magic/mpbar', [f'title @s actionbar {j([{"text": "MP ", "color": "aqua", "bold": True}, {"score": {"name": "@s", "objective": "tk.mp"}, "color": "aqua"}, {"text": " / ", "color": "dark_aqua"}, {"score": {"name": "@s", "objective": "tk.mpmax"}, "color": "dark_aqua"}])}'])
fn('magic/power', [  # 威力 = もと + Lv/2
    '$scoreboard players set #p tk.tmp $(base)',
    'scoreboard players operation #l tk.tmp = @s tk.lv', 'scoreboard players operation #l tk.tmp /= #2 tk.const',
    'scoreboard players operation #p tk.tmp += #l tk.tmp',
    'execute if score @s tk.job matches 2 run scoreboard players operation #p tk.tmp += #l tk.tmp',
    'execute store result storage tsumiki:tmp p.d int 1 run scoreboard players get #p tk.tmp'])
fn('magic/hurt', [f'$damage @s $(d) minecraft:magic by {CASTER}'])
HURT = 'function tsumiki:magic/hurt with storage tsumiki:tmp p'


def ray(name, step_fx, hit, steps=40, dist=0.7, pierce=False):
    """視線の先へ1歩ずつ進むレイ。敵か壁に当たったら hit を実行"""
    body = ['scoreboard players add #st tk.tmp 1'] + step_fx
    if pierce:
        body.append(f'execute as {ENEMY},distance=..1.4,tag=!tk.hit] run function tsumiki:magic/pierce_hit')
    else:
        body.append(f'execute if entity {ENEMY},distance=..1.3] run return run function {hit}')
    body += [f'execute unless block ~ ~ ~ #tsumiki:passable run return run function {hit}',
             f'execute if score #st tk.tmp matches {steps}.. run return run function {hit}',
             f'execute positioned ^ ^ ^{dist} run function tsumiki:magic/ray/{name}']
    fn(f'magic/ray/{name}', body)
    return [f'scoreboard players set #st tk.tmp 0', f'execute positioned ^ ^ ^1 run function tsumiki:magic/ray/{name}']


def ring(particle, r, y, n=16, extra='0 0 0 0 1'):
    import math
    return [f'particle {particle} ^{r * math.cos(2 * math.pi * k / n):.2f} ^{y} ^{r * math.sin(2 * math.pi * k / n):.2f} {extra} force'
            for k in range(n)]


def column(particles, h=12, zig=True):
    out = []
    for k in range(h, -1, -1):
        dx = ((k * 37) % 7 - 3) * 0.12 if zig else 0
        dz = ((k * 53) % 7 - 3) * 0.12 if zig else 0
        for p in particles:
            out.append(f'particle {p} ~{dx:.2f} ~{k} ~{dz:.2f} 0.08 0.3 0.08 0 3 force')
    return out


# --- まほうつかい
fn('magic/s/fire', ['function tsumiki:magic/power {base:7}', 'playsound minecraft:entity.blaze.shoot player @a ~ ~ ~ 1 1.1'] +
   ray('fire', ['particle minecraft:flame ~ ~ ~ 0.08 0.08 0.08 0.02 6 force', 'particle minecraft:small_flame ~ ~ ~ 0.15 0.15 0.15 0.01 3 force',
                'particle minecraft:lava ~ ~ ~ 0 0 0 0 1 force'], 'tsumiki:magic/hit/fire', steps=48))
fn('magic/hit/fire', ['particle minecraft:explosion ~ ~ ~ 0.6 0.6 0.6 0 5 force',
                      'particle minecraft:flame ~ ~ ~ 0.2 0.2 0.2 0.25 90 force', 'particle minecraft:lava ~ ~ ~ 0.6 0.6 0.6 0 14 force',
                      'playsound minecraft:entity.generic.explode player @a ~ ~ ~ 0.8 1.4',
                      f'execute as {ENEMY},distance=..2.8] run {HURT}'])
fn('magic/s/thunder', ['function tsumiki:magic/power {base:12}', 'playsound minecraft:entity.evoker.cast_spell player @a ~ ~ ~ 1 1.2'] +
   ray('thunder', ['particle minecraft:electric_spark ~ ~ ~ 0.05 0.05 0.05 0.3 4 force'], 'tsumiki:magic/hit/thunder', steps=40, dist=1))
fn('magic/hit/thunder', ['function tsumiki:magic/fx/bolt',
                         f'execute as {ENEMY},distance=..8,limit=4,sort=nearest] at @s run function tsumiki:magic/fx/bolt_hit'])
fn('magic/fx/bolt', column(['minecraft:end_rod', 'minecraft:electric_spark']) + [
    'particle minecraft:firework ~ ~0.5 ~ 0.3 0.3 0.3 0.3 40 force', 'particle minecraft:explosion ~ ~ ~ 0 0 0 0 1 force',
    'playsound minecraft:entity.lightning_bolt.thunder player @a ~ ~ ~ 0.6 1.3',
    'playsound minecraft:entity.lightning_bolt.impact player @a ~ ~ ~ 1 1'])
fn('magic/fx/bolt_hit', ['function tsumiki:magic/fx/bolt', HURT, 'effect give @s minecraft:slowness 2 3 true', 'effect give @s minecraft:glowing 3 0 true'])
fn('magic/s/meteor', ['function tsumiki:magic/power {base:16}', 'playsound minecraft:entity.wither.shoot player @a ~ ~ ~ 1 0.6',
                      'title @a[distance=..40] subtitle {"text":"空から 炎が ふりそそぐ！","color":"gold"}',
                      'title @a[distance=..40] title ""'] +
   ray('meteor', ['particle minecraft:flame ~ ~ ~ 0 0 0 0 1 force'], 'tsumiki:magic/hit/meteor', steps=36, dist=1))
fn('magic/hit/meteor', ['summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}'] * 6 + [
    'spreadplayers ~ ~ 1 5 false @e[type=minecraft:marker,tag=tk.met]',
    'execute as @e[type=minecraft:marker,tag=tk.met] at @s run function tsumiki:magic/fx/meteor_one',
    'kill @e[type=minecraft:marker,tag=tk.met]',
    'particle minecraft:explosion_emitter ~ ~ ~ 1 0 1 0 3 force',
    f'execute as {ENEMY},distance=..6] run {HURT}'])
fn('magic/fx/meteor_one', ['scoreboard players set #ms tk.tmp 0',
                           'execute positioned ~7 ~18 ~4 facing entity @s feet run function tsumiki:magic/fx/meteor_trail',
                           'particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force',
                           'particle minecraft:flame ~ ~0.5 ~ 0.4 0.3 0.4 0.3 120 force', 'particle minecraft:lava ~ ~ ~ 1 0.3 1 0 20 force',
                           'playsound minecraft:entity.generic.explode player @a ~ ~ ~ 1 0.7',
                           f'execute as {ENEMY},distance=..3] run {HURT}'])
fn('magic/fx/meteor_trail', ['scoreboard players add #ms tk.tmp 1',
                             'particle minecraft:flame ~ ~ ~ 0.25 0.25 0.25 0.02 10 force', 'particle minecraft:large_smoke ~ ~ ~ 0.2 0.2 0.2 0.01 3 force',
                             'particle minecraft:lava ~ ~ ~ 0 0 0 0 1 force',
                             'execute if score #ms tk.tmp matches ..21 positioned ^ ^ ^1 run function tsumiki:magic/fx/meteor_trail'])
# --- そうりょ
fn('magic/s/heal', ['execute as @a[distance=..8] at @s run function tsumiki:magic/fx/heal_one',
                    'particle minecraft:totem_of_undying ~ ~1 ~ 0.6 1 0.6 0.4 60 force', 'particle minecraft:end_rod ~ ~0.2 ~ 2 0.1 2 0.05 40 force'] +
   ring('minecraft:happy_villager', 3, 0.2, 20) + [
    'playsound minecraft:block.amethyst_block.chime player @a ~ ~ ~ 1 1', 'playsound minecraft:item.totem.use player @a ~ ~ ~ 0.3 1.6'])
fn('magic/fx/heal_one', ['execute if score @a[tag=tk.caster,limit=1] tk.lv matches ..9 run effect give @s minecraft:instant_health 1 0 true',
                         'execute if score @a[tag=tk.caster,limit=1] tk.lv matches 10.. run effect give @s minecraft:instant_health 1 1 true',
                         'effect give @s minecraft:regeneration 5 0 true',
                         'particle minecraft:heart ~ ~2 ~ 0.4 0.3 0.4 0 6 force'])
fn('magic/s/guard', ['execute as @a[distance=..8] run effect give @s minecraft:resistance 20 1 true',
                     'execute as @a[distance=..8] run effect give @s minecraft:absorption 20 1 true',
                     'execute at @a[distance=..8] run particle minecraft:enchant ~ ~1 ~ 0.5 1 0.5 1 120 force'] +
   ring('minecraft:glow', 2.2, 0.2, 24) + ring('minecraft:glow', 2.2, 1.2, 24) + ring('minecraft:end_rod', 2.2, 2.2, 16) + [
    'playsound minecraft:block.beacon.activate player @a ~ ~ ~ 1 1.4'])
fn('magic/s/holy', ['function tsumiki:magic/power {base:14}',
                    f'execute as {ENEMY},distance=..10] at @s run function tsumiki:magic/fx/holy_one',
                    'particle minecraft:end_rod ~ ~1 ~ 1 1 1 0.2 60 force',
                    'playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 1 1.6',
                    'playsound minecraft:entity.firework_rocket.twinkle player @a ~ ~ ~ 1 1'])
fn('magic/fx/holy_one', column(['minecraft:end_rod', 'minecraft:glow'], h=10, zig=False) + [
    'particle minecraft:firework ~ ~1 ~ 0.4 0.6 0.4 0.2 40 force', HURT,
    f'execute if entity @s[type=#minecraft:undead] run {HURT}'])
# --- せんし
fn('magic/s/spin', ['function tsumiki:magic/power {base:7}', f'execute as {ENEMY},distance=..4.2] run {HURT}',
                    'particle minecraft:crit ~ ~1 ~ 2 0.4 2 0.3 60 force'] +
   [ln.replace('^', '~') for ln in ring('minecraft:sweep_attack', 2.6, 1, 14)] + [
    'playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1 0.8', 'playsound minecraft:entity.player.attack.strong player @a ~ ~ ~ 1 0.8'])
fn('magic/s/warcry', ['effect give @s minecraft:strength 15 0 true', 'effect give @s minecraft:resistance 15 0 true',
                      f'execute as {ENEMY},distance=..12] at @s run function tsumiki:magic/fx/cry_one',
                      'particle minecraft:sonic_boom ~ ~1 ~ 0 0 0 0 1 force'] +
   [ln.replace('^', '~') for ln in ring('minecraft:dust{color:[1.0,0.45,0.0],scale:2.0}', 3, 0.5, 24)] + [
    'playsound minecraft:entity.ravager.roar player @a ~ ~ ~ 1 1.1'])
fn('magic/fx/cry_one', ['effect give @s minecraft:glowing 10 0 true', 'effect give @s minecraft:weakness 10 1 true',
                        'effect give @s minecraft:slowness 3 2 true', 'particle minecraft:angry_villager ~ ~1.5 ~ 0.3 0.3 0.3 0 4 force'])
fn('magic/s/quake', ['function tsumiki:magic/power {base:13}', 'scoreboard players set #st tk.tmp 0',
                     'playsound minecraft:entity.generic.explode player @a ~ ~ ~ 1 0.5',
                     'execute at @s anchored feet rotated ~ 0 positioned ^ ^ ^1.5 run function tsumiki:magic/fx/quake',
                     f'tag {ENEMY}] remove tk.hit'])
fn('magic/fx/quake', ['scoreboard players add #st tk.tmp 1',
                      'particle minecraft:block{block_state:{id:"minecraft:dirt"}} ~ ~0.2 ~ 0.6 0.2 0.6 0 40 force',
                      'particle minecraft:explosion ~ ~0.3 ~ 0.2 0 0.2 0 1 force', 'particle minecraft:lava ~ ~0.2 ~ 0.4 0 0.4 0 2 force',
                      f'execute as {ENEMY},distance=..2.2,tag=!tk.hit] run function tsumiki:magic/fx/quake_hit',
                      'execute if score #st tk.tmp matches ..11 positioned ^ ^ ^1 run function tsumiki:magic/fx/quake'])
fn('magic/fx/quake_hit', ['tag @s add tk.hit', HURT, 'effect give @s minecraft:levitation 1 4 true'])
# --- かりゅうど
fn('magic/s/pierce', ['function tsumiki:magic/power {base:8}', 'playsound minecraft:entity.arrow.shoot player @a ~ ~ ~ 1 0.6',
                      'playsound minecraft:entity.firework_rocket.blast player @a ~ ~ ~ 0.6 1.4'] +
   ray('pierce', ['particle minecraft:crit ~ ~ ~ 0.05 0.05 0.05 0.1 4 force', 'particle minecraft:enchanted_hit ~ ~ ~ 0 0 0 0.05 2 force',
                  'particle minecraft:end_rod ~ ~ ~ 0 0 0 0 1 force'], 'tsumiki:magic/hit/pierce', steps=56, pierce=True) + [
    f'tag {ENEMY}] remove tk.hit'])
fn('magic/pierce_hit', ['tag @s add tk.hit', HURT, 'particle minecraft:crit ~ ~1 ~ 0.3 0.5 0.3 0.4 30 force'])
fn('magic/hit/pierce', ['particle minecraft:enchanted_hit ~ ~ ~ 0.2 0.2 0.2 0.3 20 force'])
fn('magic/s/wind', ['effect give @s minecraft:speed 10 2 true', 'effect give @s minecraft:jump_boost 10 1 true',
                    'particle minecraft:gust ~ ~0.5 ~ 1 0.3 1 0 6 force', 'particle minecraft:cloud ~ ~0.2 ~ 1 0.2 1 0.1 50 force'] +
   [ln.replace('^', '~') for ln in ring('minecraft:cloud', 1.6, 0.1, 16)] + [
    'playsound minecraft:entity.breeze.wind_burst player @a ~ ~ ~ 1 1.2'])
fn('magic/s/rain', ['function tsumiki:magic/power {base:9}', 'playsound minecraft:entity.arrow.shoot player @a ~ ~ ~ 1 0.5'] +
   ray('rain', ['particle minecraft:crit ~ ~ ~ 0 0 0 0 1 force'], 'tsumiki:magic/hit/rain', steps=36, dist=1))
fn('magic/hit/rain', ['summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}'] * 10 + [
    'spreadplayers ~ ~ 1 4 false @e[type=minecraft:marker,tag=tk.met]',
    'execute at @e[type=minecraft:marker,tag=tk.met] run function tsumiki:magic/fx/arrow_one',
    'kill @e[type=minecraft:marker,tag=tk.met]',
    f'execute as {ENEMY},distance=..5] run {HURT}',
    'playsound minecraft:entity.arrow.hit player @a ~ ~ ~ 1 0.8', 'playsound minecraft:entity.firework_rocket.large_blast player @a ~ ~ ~ 0.6 1.2'])
fn('magic/fx/arrow_one', column(['minecraft:crit', 'minecraft:enchanted_hit'], h=14, zig=False) + [
    'particle minecraft:explosion ~ ~0.2 ~ 0 0 0 0 1 force'])

# ---------------------------------------------------------------- 派手な敵：エリート
ELITES = {
    'fire': dict(types=['zombie', 'husk', 'drowned', 'zombie_villager'], name='ほのおの騎士', color='gold', hp=44, scale=1.35,
                 gear=['armor.head with minecraft:golden_helmet', 'armor.chest with minecraft:golden_chestplate', 'weapon.mainhand with minecraft:golden_sword'],
                 aura=['particle minecraft:flame ~ ~1 ~ 0.35 0.6 0.35 0.01 6', 'particle minecraft:lava ~ ~1 ~ 0.3 0.5 0.3 0 1'],
                 breath=('minecraft:flame', 'minecraft:lava', 'fire')),
    'ice': dict(types=['skeleton', 'stray', 'bogged'], name='こおりの射手', color='aqua', hp=36, scale=1.25,
                gear=['armor.head with minecraft:diamond_helmet'],
                aura=['particle minecraft:snowflake ~ ~1 ~ 0.35 0.6 0.35 0.01 6', 'particle minecraft:end_rod ~ ~1.5 ~ 0.3 0.4 0.3 0 1'],
                breath=('minecraft:snowflake', 'minecraft:end_rod', 'ice')),
    'poison': dict(types=['spider', 'cave_spider'], name='どくぐもの女王', color='dark_green', hp=60, scale=2.2, gear=[],
                   aura=['particle minecraft:dust{color:[0.3,0.9,0.2],scale:1.5} ~ ~0.6 ~ 0.6 0.3 0.6 0 6', 'particle minecraft:item_slime ~ ~0.5 ~ 0.6 0.2 0.6 0 2'],
                   breath=('minecraft:item_slime', 'minecraft:dust{color:[0.3,0.9,0.2],scale:1.5}', 'poison')),
}
seen = ['tag @s add tk.seen',
        'execute if entity @s[type=minecraft:slime] if data entity @s {Size:0} if predicate tsumiki:chance_gold run return run function tsumiki:mob/gold',
        'execute store result score #r tk.tmp run random value 1..100',
        'execute unless score #r tk.tmp matches ..7 run return 0']
for k, E in ELITES.items():
    for t in E['types']:
        seen.append(f'execute if entity @s[type=minecraft:{t}] run return run function tsumiki:mob/elite/{k}')
    fn(f'mob/elite/{k}', [
        'tag @s add tk.elite', f'tag @s add tk.e.{k}',
        f'data merge entity @s {{CustomName:{{text:"{E["name"]}",color:"{E["color"]}",bold:true}},CustomNameVisible:1b}}',
        f'attribute @s minecraft:max_health base set {E["hp"]}', f'attribute @s minecraft:scale base set {E["scale"]}',
        f'data merge entity @s {{Health:{E["hp"]}f}}', 'effect give @s minecraft:fire_resistance infinite 0 true'] +
        [f'item replace entity @s {g}' for g in E['gear']] +
        ['particle minecraft:totem_of_undying ~ ~1 ~ 0.4 0.8 0.4 0.3 20'])
    p1, p2, kind = E['breath']
    fn(f'mob/aura/{k}', [f'{a} force @a[distance=..48]' for a in E['aura']] + [
        'scoreboard players add @s tk.t 1',
        f'execute if score @s tk.t matches 8.. if entity @a[distance=..9,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {{p:"{p1}",q:"{p2}",kind:"{kind}",n:12}}'])
fn('mob/seen', seen)
fn('mob/slime', ['function tsumiki:mob/seen'])  # 旧名との互換
fn('mob/elite_killed', ['advancement revoke @s only tsumiki:elite_kill', 'scoreboard players add @s tk.gain 50', 'give @s minecraft:emerald 2',
                        f'tellraw @s {j({"text": "強敵を たおした！ けいけんち +50 と エメラルドを 手に入れた！", "color": "gold"})}',
                        'playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.5 1.6'])

# --- 吐息（エリート・飛竜・竜で共用）：その敵から 近くのプレイヤーへ 炎/氷/毒 の帯を はなつ
fn('mob/breath', [
    'scoreboard players set @s tk.t 0', 'tag @s add tk.breather', 'scoreboard players set #bs tk.tmp 0',
    '$scoreboard players set #bmax tk.tmp $(n)',
    'playsound minecraft:entity.ender_dragon.shoot hostile @a[distance=..40] ~ ~ ~ 1 1.2',
    '$execute facing entity @p[gamemode=!creative,gamemode=!spectator] eyes positioned ^ ^ ^1 run function tsumiki:mob/breath_step {p:"$(p)",q:"$(q)",kind:"$(kind)"}',
    'tag @s remove tk.breather', 'tag @a remove tk.burned'])
fn('mob/breath_step', [
    'scoreboard players add #bs tk.tmp 1',
    '$particle $(p) ~ ~ ~ 0.25 0.25 0.25 0.03 10 force @a[distance=..64]',
    '$particle $(q) ~ ~ ~ 0.2 0.2 0.2 0 2 force @a[distance=..64]',
    '$execute as @a[distance=..1.7,tag=!tk.burned,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/hit/$(kind)',
    'execute if score #bs tk.tmp >= #bmax tk.tmp run return 0',
    'execute unless block ~ ~ ~ #tsumiki:passable run return run particle minecraft:explosion ~ ~ ~ 0 0 0 0 1 force',
    '$execute positioned ^ ^ ^0.8 run function tsumiki:mob/breath_step {p:"$(p)",q:"$(q)",kind:"$(kind)"}'])
BY = 'by @e[tag=tk.breather,limit=1]'
fn('mob/hit/fire', ['tag @s add tk.burned', f'damage @s 5 minecraft:in_fire {BY}'])
fn('mob/hit/dragon', ['tag @s add tk.burned', f'damage @s 9 minecraft:in_fire {BY}'])
fn('mob/hit/ice', ['tag @s add tk.burned', f'damage @s 4 minecraft:freeze {BY}', 'effect give @s minecraft:slowness 3 2'])
fn('mob/hit/poison', ['tag @s add tk.burned', f'damage @s 3 minecraft:mob_attack {BY}', 'effect give @s minecraft:poison 4 1'])

# ---------------------------------------------------------------- 飛竜（夜空に あらわれる 巨大な 空飛ぶ竜）
WYVERN = ('summon minecraft:phantom ~ ~ ~ {CustomName:{text:"ひりゅう",color:"red",bold:true},CustomNameVisible:1b,'
          'Tags:["tk.wyvern","tk.elite","tk.seen"],Health:60f,attributes:[{id:"minecraft:max_health",base:60d},'
          '{id:"minecraft:scale",base:3.5d},{id:"minecraft:attack_damage",base:7d},{id:"minecraft:follow_range",base:64d}],'
          'active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}')
fn('mob/wyvern_try', [
    'execute if entity @e[type=minecraft:phantom,tag=tk.wyvern,distance=..96] run return 0',
    'execute store result score #r tk.tmp run random value 1..100',
    'execute unless score #r tk.tmp matches ..35 run return 0',
    'execute store result score #d tk.tmp run random value 1..4',
    'execute if score #d tk.tmp matches 1 positioned ~28 ~22 ~ run function tsumiki:mob/wyvern_spawn',
    'execute if score #d tk.tmp matches 2 positioned ~-28 ~22 ~ run function tsumiki:mob/wyvern_spawn',
    'execute if score #d tk.tmp matches 3 positioned ~ ~22 ~28 run function tsumiki:mob/wyvern_spawn',
    'execute if score #d tk.tmp matches 4 positioned ~ ~22 ~-28 run function tsumiki:mob/wyvern_spawn'])
fn('mob/wyvern_spawn', [WYVERN, 'particle minecraft:flame ~ ~ ~ 2 1 2 0.1 120 force',
                        'playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..96] ~ ~ ~ 2 1.3',
                        f'tellraw @a[distance=..96] {j({"text": "夜空に 炎を まとった ひりゅうが あらわれた！", "color": "red", "bold": True})}'])
fn('mob/wyvern', ['particle minecraft:flame ~ ~ ~ 1.2 0.4 1.2 0.02 8 force @a[distance=..96]',
                  'particle minecraft:large_smoke ~ ~ ~ 1 0.3 1 0.01 2 force @a[distance=..96]',
                  'scoreboard players add @s tk.t 1',
                  'execute if score @s tk.t matches 8.. if entity @a[distance=..22,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:flame",q:"minecraft:lava",kind:"fire",n:28}'])

# ---------------------------------------------------------------- 竜のボス ヴァルガ
fn('dragon/summon', [
    'execute if entity @e[type=minecraft:phantom,tag=tk.dragon] run return 0',
    'execute at @e[type=minecraft:villager,tag=tk.npc,limit=1] positioned ~ ~30 ~-20 run return run function tsumiki:dragon/summon_here',
    'execute at @s positioned ~ ~30 ~-20 run function tsumiki:dragon/summon_here'])
fn('dragon/summon_here', [
    'summon minecraft:phantom ~ ~ ~ {CustomName:{text:"空の覇者 ヴァルガ",color:"dark_red",bold:true},CustomNameVisible:1b,'
    'PersistenceRequired:1b,Tags:["tk.dragon","tk.seen"],Health:360f,attributes:[{id:"minecraft:max_health",base:360d},'
    '{id:"minecraft:scale",base:8d},{id:"minecraft:attack_damage",base:12d},{id:"minecraft:follow_range",base:96d},{id:"minecraft:armor",base:6d}],'
    'active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}',
    'particle minecraft:explosion_emitter ~ ~ ~ 3 2 3 0 8 force', 'particle minecraft:flame ~ ~ ~ 4 3 4 0.2 400 force',
    'playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..128] ~ ~ ~ 3 0.7',
    'title @a[distance=..128] times 10 60 20',
    f'title @a[distance=..128] subtitle {j({"text": "空の覇者 ヴァルガが あらわれた！", "color": "red"})}',
    f'title @a[distance=..128] title {j({"text": "ボスせんとう", "color": "dark_red", "bold": True})}'])
fn('dragon/tick', [  # 10tickごと
    'particle minecraft:flame ~ ~ ~ 3 1 3 0.03 30 force @a[distance=..128]',
    'particle minecraft:large_smoke ~ ~ ~ 2.5 1 2.5 0.02 6 force @a[distance=..128]',
    'scoreboard players add @s tk.t 1',
    'execute if score @s tk.t matches 6 if entity @a[distance=..40,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:flame",q:"minecraft:soul_fire_flame",kind:"dragon",n:50}',
    'execute if score @s tk.t matches 6 run scoreboard players set @s tk.t 7',
    'scoreboard players add @s tk.t2 1',
    'execute if score @s tk.t2 matches 20.. run function tsumiki:dragon/firerain',
    'execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health',
    'execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..180 run function tsumiki:dragon/angry',
    'execute if score @s tk.t matches 12.. run scoreboard players set @s tk.t 0'])
fn('dragon/firerain', [
    'scoreboard players set @s tk.t2 0',
    f'tellraw @a[distance=..64] {j({"text": "ヴァルガが 炎の雨を ふらせる！ 赤い輪から はなれろ！", "color": "red"})}',
    'execute at @a[distance=..64,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["tk.rain"]}',
    'playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..64] ~ ~ ~ 1.5 1.1'])
fn('dragon/rain_tick', [  # 1tickごと（マーカーとして）
    'scoreboard players add @s tk.t 1'] + [ln.replace('^', '~') for ln in ring('minecraft:dust{color:[1.0,0.1,0.0],scale:2.0}', 2.2, 0.15, 16)] + [
    'execute if score @s tk.t matches 30.. run function tsumiki:dragon/rain_hit'])
fn('dragon/rain_hit', column(['minecraft:flame', 'minecraft:lava'], h=16, zig=False) + [
    'particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force', 'particle minecraft:flame ~ ~0.5 ~ 1 0.3 1 0.2 80 force',
    'playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1 0.8',
    'execute as @a[distance=..2.4,gamemode=!creative,gamemode=!spectator] run damage @s 10 minecraft:in_fire by @e[type=minecraft:phantom,tag=tk.dragon,limit=1]',
    'kill @s'])
fn('dragon/angry', ['tag @s add tk.angry',
                    'execute positioned ~6 ~ ~ run ' + WYVERN, 'execute positioned ~-6 ~ ~ run ' + WYVERN,
                    'effect give @s minecraft:speed infinite 1 true',
                    f'tellraw @a[distance=..96] {j({"text": "ヴァルガが 怒りの さけびを あげ、ひりゅうを よびよせた！", "color": "dark_red", "bold": True})}',
                    'playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..96] ~ ~ ~ 3 0.5'])
fn('dragon/bar', [
    'execute unless entity @e[type=minecraft:phantom,tag=tk.dragon] run return run bossbar set tsumiki:dragon visible false',
    'execute as @e[type=minecraft:phantom,tag=tk.dragon,limit=1] at @s run function tsumiki:dragon/bar_here'])
fn('dragon/bar_here', ['bossbar set tsumiki:dragon visible true', 'bossbar set tsumiki:dragon players @a[distance=..96]',
                       'execute store result bossbar tsumiki:dragon value run data get entity @s Health'])
fn('dragon/killed', [
    'advancement revoke @s only tsumiki:dragon_kill',
    'execute at @s run particle minecraft:totem_of_undying ~ ~3 ~ 3 3 3 0.6 300 force',
    'execute at @s run particle minecraft:firework ~ ~5 ~ 4 4 4 0.3 200 force',
    f'tellraw @a {j([{"selector": "@s", "color": "yellow"}, {"text": " は 空の覇者ヴァルガを たおした！", "color": "gold", "bold": True}])}',
    'execute as @a[scores={tk.q=8,tk.ready=0}] at @s run function tsumiki:quest/ready',
    'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.8'])

# ---------------------------------------------------------------- 既存の処理への つなぎこみ
for name, crit in [('tk.job', 'dummy'), ('tk.jobsel', 'trigger'), ('tk.menu', 'trigger'), ('tk.mp', 'dummy'), ('tk.mpmax', 'dummy'),
                   ('tk.cd', 'dummy'), ('tk.use', 'minecraft.used:minecraft.carrot_on_a_stick'), ('tk.t2', 'dummy')]:
    objs.append((name, crit, None))
addto('load', [f'scoreboard objectives add {n} {c}' for n, c, _ in objs[-8:]] + [
    'scoreboard players set #2 tk.const 2',
    f'bossbar add tsumiki:dragon {j({"text": "空の覇者 ヴァルガ", "color": "dark_red"})}',
    'bossbar set tsumiki:dragon color red', 'bossbar set tsumiki:dragon style notched_12', 'bossbar set tsumiki:dragon max 360'])
fn('tick', [
    'execute as @e[type=minecraft:zombie,tag=tk.golem] at @s run function tsumiki:boss/tick',
    'scoreboard players remove @a[scores={tk.cd=1..}] tk.cd 1',
    'execute as @a[scores={tk.use=1..}] at @s anchored eyes run function tsumiki:magic/use',
    'execute as @e[type=minecraft:marker,tag=tk.rain] at @s run function tsumiki:dragon/rain_tick'])
loop_extra = [
    'scoreboard players enable @a tk.jobsel', 'scoreboard players enable @a tk.menu',
    'execute as @a[scores={tk.jobsel=1..}] at @s run function tsumiki:job/select',
    'execute as @a[scores={tk.menu=1..}] run function tsumiki:job/menu',
    'scoreboard players add @a[scores={tk.job=1..}] tk.mp 1', 'scoreboard players add @a[scores={tk.job=2..3}] tk.mp 1',
    'execute as @a[scores={tk.job=1..}] if score @s tk.mp > @s tk.mpmax run scoreboard players operation @s tk.mp = @s tk.mpmax',
    'execute as @a if items entity @s weapon.mainhand *[custom_data~{tk_spell:1b}] run function tsumiki:magic/mpbar',
    'execute as @e[type=#tsumiki:enemies,tag=!tk.seen] run function tsumiki:mob/seen'] + [
    f'execute as @e[tag=tk.e.{k}] at @s run function tsumiki:mob/aura/{k}' for k in ELITES] + [
    'execute as @e[type=minecraft:phantom,tag=tk.wyvern] at @s run function tsumiki:mob/wyvern',
    'execute as @e[type=minecraft:phantom,tag=tk.dragon] at @s run function tsumiki:dragon/tick',
    'function tsumiki:dragon/bar',
    'scoreboard players add #wy tk.t 1',
    'execute if score #wy tk.t matches 120.. run function tsumiki:mob/wyvern_check']
fn('mob/wyvern_check', [
    'scoreboard players set #wy tk.t 0',
    'execute store result score #time tk.tmp run time query minecraft:day',
    'execute unless score #time tk.tmp matches 13000..23000 run return 0',
    'execute as @a[gamemode=!spectator] at @s if predicate tsumiki:sky run function tsumiki:mob/wyvern_try'])
loop_key = f'data/{NS}/function/loop.mcfunction'
files[loop_key] = files[loop_key].replace(
    'execute as @e[type=minecraft:slime,tag=!tk.seen] run function tsumiki:mob/slime\n', '') + '\n'.join(loop_extra) + '\n'
addto('player/init', ['scoreboard players set @s tk.job 0', 'scoreboard players set @s tk.mp 0', 'scoreboard players set @s tk.cd 0'])
addto('player/respawn', ['function tsumiki:job/apply'])
lu_key = f'data/{NS}/function/exp/levelup.mcfunction'
files[lu_key] = files[lu_key].replace('function tsumiki:exp/check\n', 'function tsumiki:job/apply\nfunction tsumiki:job/unlock\nfunction tsumiki:exp/check\n')
addto('elder/intro', ['function tsumiki:job/ask'])
fn('elder/remind', [
    f'execute if score @s tk.q matches {len(Q)}.. run tellraw @s {j([ELDER, {"text": "村が どんどん にぎやかに なっていくのう。", "color": "white"}])}',
    f'execute unless score @s tk.q matches {len(Q)}.. run function tsumiki:elder/remind_q',
    f'tellraw @s {j([{"text": "　"}, {"text": "[役職を かえる]", "color": "aqua", "click_event": {"action": "run_command", "command": "/trigger tk.menu"}}])}',
    'execute unless score @s tk.job matches 1.. run function tsumiki:job/ask'])
fn('elder/remind_q', elder('こまったことが あれば いつでも 来るのじゃぞ。') + [
    'function tsumiki:quest/desc',
    'execute if score @s tk.q matches 7 unless entity @e[type=minecraft:zombie,tag=tk.golem] run function tsumiki:boss/summon',
    'execute if score @s tk.q matches 8 unless entity @e[type=minecraft:phantom,tag=tk.dragon] run function tsumiki:dragon/summon'])
st_key = f'data/{NS}/function/player/status.mcfunction'
files[st_key] = files[st_key].replace('function tsumiki:quest/name\n', 'function tsumiki:job/name\n' + f'tellraw @s {j([{"text": " MP　", "color": "gray"}, {"score": {"name": "@s", "objective": "tk.mp"}, "color": "aqua"}, {"text": " / "}, {"score": {"name": "@s", "objective": "tk.mpmax"}}])}' + '\nfunction tsumiki:quest/name\n')
hp_key = f'data/{NS}/function/player/help.mcfunction'
lines = files[hp_key].rstrip('\n').split('\n')
lines[-1:-1] = [info('・役職（せんし／まほうつかい／そうりょ／かりゅうど）を えらぶと わざの アイテムが もらえる。手に持って 右クリック！'),
                info('・Lv5 と Lv12 で あたらしい わざを おぼえる。MPは 時間で 回復'),
                info('・夜空には 炎の ひりゅう、地上には 光る 強敵（ほのおの騎士・こおりの射手・どくぐもの女王）が あらわれる'),
                f'tellraw @s {j([{"text": "・役職を えらぶ／かえる： ", "color": "aqua"}, {"text": "[/trigger tk.menu]", "color": "yellow", "click_event": {"action": "run_command", "command": "/trigger tk.menu"}}])}']
files[hp_key] = '\n'.join(lines) + '\n'
un_key = f'data/{NS}/function/uninstall.mcfunction'
files[un_key] = files[un_key].replace('bossbar remove tsumiki:golem\n', 'bossbar remove tsumiki:golem\nbossbar remove tsumiki:dragon\nkill @e[tag=tk.wyvern]\nkill @e[tag=tk.dragon]\nkill @e[tag=tk.rain]\n' +
                                      ''.join(f'execute as @a run attribute @s minecraft:{ATTR_OF[i]} modifier remove tsumiki:{i}\n' for i in ALLMODS))
files[un_key] = files[un_key].replace('tag @a remove tk.init\n', 'tag @a remove tk.init\n' + ''.join(f'scoreboard objectives remove {n}\n' for n, _, _ in objs[-8:]), 1)
