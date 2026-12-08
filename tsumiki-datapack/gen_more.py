# gen.py から読みこまれる拡張その3：あたらしい役職のわざ・乗り物・敵・ダンジョン（氷の城・ピラミッド・天空の塔）
# （gen.py / gen_rpg.py / gen_world.py の関数と表をそのまま使う）
import math

# ================================================================= あたらしい役職のわざ
# --- まものつかい
PET_BASE = 'Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,'


def pet(typ, name, color, extra, n=1, spread=1.5):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / max(n, 1)
        out.append(f'summon minecraft:{typ} ^{spread * math.cos(a):.2f} ^ ^{spread * math.sin(a) + 1:.2f} '
                   f'{{{PET_BASE}CustomName:{{text:"{name}",color:"{color}"}},{extra}}}')
    return out + ['execute as @e[tag=tk.newpet] run data modify entity @s Owner set from entity @a[tag=tk.caster,limit=1] UUID',
                  'execute at @e[tag=tk.newpet] run particle minecraft:poof ~ ~0.6 ~ 0.4 0.4 0.4 0.05 20 force',
                  'tag @e[tag=tk.newpet] remove tk.newpet']


WOLF = ('attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],'
        'Health:30f')
fn('magic/s/wolves', pet('wolf', 'なかまの おおかみ', 'green', WOLF, 2) + [
    'particle minecraft:happy_villager ~ ~1 ~ 1.5 0.5 1.5 0 30 force',
    'playsound minecraft:entity.wolf_big.growl player @a ~ ~ ~ 1 1'])
fn('magic/s/golem', [
    'summon minecraft:iron_golem ^ ^ ^2 {PlayerCreated:1b,Tags:["tk.pet","tk.bigpet"],CustomNameVisible:1b,'
    'CustomName:{text:"なかまの ゴーレム",color:"white"},attributes:[{id:"minecraft:max_health",base:120d},{id:"minecraft:scale",base:1.3d}],Health:120f}',
    'particle minecraft:block{block_state:{id:"minecraft:iron_block"}} ^ ^1 ^2 1 1.5 1 0 120 force',
    'particle minecraft:explosion ^ ^1 ^2 0.5 0.5 0.5 0 3 force',
    'playsound minecraft:entity.iron_golem.repair player @a ~ ~ ~ 1 0.6', 'playsound minecraft:block.anvil.land player @a ~ ~ ~ 0.6 0.6'])
fn('magic/s/stampede', ['function tsumiki:magic/power {base:10}'] + pet('wolf', 'けものの むれ', 'gold', WOLF, 6, 2.5) + [
    f'execute as {ENEMY},distance=..8] at @s run function tsumiki:magic/fx/stampede_hit'] +
   [ln.replace('^', '~') for ln in ring('minecraft:dust{color:[0.9,0.7,0.2],scale:2.0}', 4, 0.3, 28)] + [
    'particle minecraft:block{block_state:{id:"minecraft:dirt"}} ~ ~0.3 ~ 4 0.2 4 0 200 force',
    'playsound minecraft:entity.wolf_big.growl player @a ~ ~ ~ 1 0.8', 'playsound minecraft:entity.ravager.roar player @a ~ ~ ~ 0.6 1.4'])
fn('magic/fx/stampede_hit', [HURT, 'effect give @s minecraft:levitation 1 2 true', 'particle minecraft:crit ~ ~1 ~ 0.4 0.4 0.4 0.3 20 force'])
fn('pet/tick', ['scoreboard players add @s tk.t 1',
                'execute if entity @s[tag=!tk.bigpet] if score @s tk.t matches 90.. run function tsumiki:pet/poof',
                'execute if entity @s[tag=tk.bigpet] if score @s tk.t matches 120.. run function tsumiki:pet/poof'])
fn('pet/poof', ['particle minecraft:poof ~ ~0.6 ~ 0.4 0.4 0.4 0.05 20 force', 'tp @s ~ -400 ~', 'kill @s'])
# --- とうぞく
fn('magic/s/shadow', ['function tsumiki:magic/power {base:7}', 'scoreboard players set #st tk.tmp 0',
                      'particle minecraft:large_smoke ~ ~1 ~ 0.3 0.6 0.3 0.02 30 force',
                      'playsound minecraft:entity.enderman.teleport player @a ~ ~ ~ 1 1.4',
                      'execute anchored feet rotated ~ 0 positioned ^ ^ ^1 run function tsumiki:magic/fx/blink',
                      f'tag {ENEMY}] remove tk.hit'])
fn('magic/fx/blink', [
    'scoreboard players add #st tk.tmp 1',
    'particle minecraft:portal ~ ~1 ~ 0.2 0.5 0.2 0.5 8 force', 'particle minecraft:smoke ~ ~1 ~ 0.1 0.4 0.1 0 4 force',
    f'execute as {ENEMY},distance=..1.8,tag=!tk.hit] run function tsumiki:magic/fx/blink_hit',
    'execute unless block ^ ^ ^1 #tsumiki:passable run return run function tsumiki:magic/fx/blink_end',
    'execute unless block ^ ^1 ^1 #tsumiki:passable run return run function tsumiki:magic/fx/blink_end',
    'execute if score #st tk.tmp matches 8.. run return run function tsumiki:magic/fx/blink_end',
    'execute positioned ^ ^ ^1 run function tsumiki:magic/fx/blink'])
fn('magic/fx/blink_hit', ['tag @s add tk.hit', HURT, 'particle minecraft:sweep_attack ~ ~1 ~ 0.2 0.2 0.2 0 2 force'])
fn('magic/fx/blink_end', ['tp @s ~ ~ ~', 'particle minecraft:large_smoke ~ ~1 ~ 0.3 0.6 0.3 0.02 30 force',
                          'particle minecraft:reverse_portal ~ ~1 ~ 0.3 0.6 0.3 0.3 40 force'])
fn('magic/s/vanish', ['effect give @s minecraft:invisibility 15 0 true', 'effect give @s minecraft:speed 15 1 true',
                      'particle minecraft:large_smoke ~ ~1 ~ 0.8 1 0.8 0.05 120 force', 'particle minecraft:squid_ink ~ ~1 ~ 0.6 0.8 0.6 0.05 40 force',
                      'playsound minecraft:entity.illusioner.mirror_move player @a ~ ~ ~ 1 1'])
fn('magic/s/steal', ['function tsumiki:magic/power {base:15}', 'playsound minecraft:entity.player.attack.crit player @a ~ ~ ~ 1 1.2'] +
   ray('steal', ['particle minecraft:enchanted_hit ~ ~ ~ 0 0 0 0.05 2 force'], 'tsumiki:magic/hit/steal', steps=6, dist=0.8))
fn('magic/hit/steal', [f'execute unless entity {ENEMY},distance=..1.6] run return run title @a[tag=tk.caster] actionbar {{"text":"ぬすめる 相手が いない","color":"gray"}}',
                       f'execute as {ENEMY},distance=..1.6,limit=1,sort=nearest] at @s run function tsumiki:magic/fx/steal_one'])
fn('magic/fx/steal_one', [HURT, 'loot spawn ~ ~1 ~ loot tsumiki:steal',
                          'particle minecraft:totem_of_undying ~ ~1 ~ 0.3 0.4 0.3 0.4 30 force', 'particle minecraft:crit ~ ~1 ~ 0.3 0.4 0.3 0.4 30 force',
                          'playsound minecraft:entity.item.pickup player @a ~ ~ ~ 1 0.6', 'playsound minecraft:block.note_block.bell player @a ~ ~ ~ 1 1.6',
                          f'tellraw @a[tag=tk.caster] {j({"text": "なにかを ぬすんだ！", "color": "gold"})}'])
data(f'data/{NS}/loot_table/steal.json', {'type': 'minecraft:command', 'pools': [
    pool(1, it('minecraft:emerald', (1, 3), 10), it('minecraft:gold_ingot', (1, 2), 6), it('minecraft:iron_ingot', (1, 3), 8),
         it('minecraft:diamond', 1, 1), it('minecraft:potion', 1, 4, HERB, 'やくそう', 'green'), it('minecraft:arrow', (4, 8), 5))]})
# --- りゅうきし
cone = []
for k in range(1, 11):
    r = 0.6 + k * 0.28
    body = [f'particle minecraft:flame ~ ~ ~ {r * 0.35:.2f} {r * 0.35:.2f} {r * 0.35:.2f} 0.03 {6 + k} force',
            f'particle minecraft:lava ~ ~ ~ {r * 0.3:.2f} {r * 0.3:.2f} {r * 0.3:.2f} 0 1 force',
            f'execute as {ENEMY},distance=..{r:.1f},tag=!tk.hit] run function tsumiki:magic/fx/cone_hit']
    if k < 10:
        body.append(f'execute unless block ~ ~ ~ #tsumiki:passable run return 0')
        body.append(f'execute positioned ^ ^ ^0.9 run function tsumiki:magic/fx/cone/{k + 1}')
    fn(f'magic/fx/cone/{k}', body)
fn('magic/fx/cone_hit', ['tag @s add tk.hit', HURT, 'data merge entity @s {Fire:80s}'])
fn('magic/s/dbreath', ['function tsumiki:magic/power {base:6}', 'playsound minecraft:entity.ender_dragon.shoot player @a ~ ~ ~ 1 1.3',
                       'playsound minecraft:item.firecharge.use player @a ~ ~ ~ 1 0.8',
                       'execute positioned ^ ^ ^1 run function tsumiki:magic/fx/cone/1', f'tag {ENEMY}] remove tk.hit'])
fn('magic/s/dive', ['function tsumiki:magic/power {base:12}', 'playsound minecraft:entity.ender_dragon.flap player @a ~ ~ ~ 1 1',
                    'particle minecraft:cloud ~ ~0.2 ~ 0.6 0.2 0.6 0.1 30 force'] +
   ray('dive', ['particle minecraft:flame ~ ~ ~ 0.1 0.1 0.1 0.01 4 force', 'particle minecraft:soul_fire_flame ~ ~ ~ 0.05 0.05 0.05 0 2 force'],
       'tsumiki:magic/hit/dive', steps=20, dist=1))
fn('magic/hit/dive', ['execute positioned ^ ^ ^-1 run tp @a[tag=tk.caster] ~ ~ ~',
                      'particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force', 'particle minecraft:flame ~ ~0.5 ~ 1.5 0.3 1.5 0.2 120 force'] +
   [ln.replace('^', '~') for ln in ring('minecraft:soul_fire_flame', 3, 0.2, 24)] + [
    'playsound minecraft:entity.generic.explode player @a ~ ~ ~ 1 0.7', 'playsound minecraft:entity.ender_dragon.growl player @a ~ ~ ~ 0.6 1.4',
    f'execute as {ENEMY},distance=..4] run function tsumiki:magic/fx/stampede_hit'])
fn('magic/s/tornado', ['execute positioned ^ ^ ^3 run summon minecraft:marker ~ ~ ~ {Tags:["tk.tornado"]}',
                       'playsound minecraft:entity.blaze.ambient player @a ~ ~ ~ 1 0.5', 'playsound minecraft:item.trident.thunder player @a ~ ~ ~ 0.6 1.6'])
for ph in range(8):
    pts = []
    for lvl in range(12):
        a = (ph * 45 + lvl * 50) * math.pi / 180
        r = 0.6 + lvl * 0.28
        pts.append(f'particle minecraft:flame ~{r * math.cos(a):.2f} ~{lvl * 0.6:.1f} ~{r * math.sin(a):.2f} 0 0 0 0.01 1 force')
        pts.append(f'particle minecraft:flame ~{-r * math.cos(a):.2f} ~{lvl * 0.6:.1f} ~{-r * math.sin(a):.2f} 0 0 0 0.01 1 force')
        if lvl % 3 == 0:
            pts.append(f'particle minecraft:lava ~{r * math.cos(a):.2f} ~{lvl * 0.6:.1f} ~{r * math.sin(a):.2f} 0 0 0 0 1 force')
    fn(f'magic/fx/tornado/{ph}', pts)
fn('magic/tornado_tick', ['scoreboard players add @s tk.t 1',
                          'scoreboard players operation #ph tk.tmp = @s tk.t', 'scoreboard players operation #ph tk.tmp %= #8 tk.const'] +
   [f'execute if score #ph tk.tmp matches {ph} run function tsumiki:magic/fx/tornado/{ph}' for ph in range(8)] + [
    f'execute if score #ph tk.tmp matches 0 as {ENEMY},distance=..4.5] run function tsumiki:magic/fx/tornado_hit',
    'execute if score #ph tk.tmp matches 0 run playsound minecraft:entity.blaze.burn player @a[distance=..24] ~ ~ ~ 1 0.6',
    'execute if score @s tk.t matches 120.. run kill @s'])
fn('magic/fx/tornado_hit', ['damage @s 5 minecraft:in_fire by @p[scores={tk.job=7}]', 'data merge entity @s {Fire:60s}',
                            'effect give @s minecraft:levitation 1 1 true'])

# ================================================================= 乗り物
MOUNTS = {  # id: (なまえ, 色, 見た目, summon, 値段, 説明, 飼い主をつける, あしあと)
    'horse': ('はやてのうま', 'gold', 'minecraft:saddle',
              'minecraft:horse ~ ~ ~ {Tame:1b,Variant:2,Health:40f,equipment:{saddle:{id:"minecraft:saddle",count:1},body:{id:"minecraft:golden_horse_armor",count:1}},'
              'drop_chances:{saddle:0.0f,body:0.0f},attributes:[{id:"minecraft:max_health",base:40d},{id:"minecraft:movement_speed",base:0.36d},{id:"minecraft:jump_strength",base:1.1d}],',
              5, '風のように はしる 名馬。ジャンプも 高い', True, 'particle minecraft:cloud ~ ~0.3 ~ 0.3 0.1 0.3 0.02 2'),
    'camel': ('キャラバンらくだ', 'yellow', 'minecraft:sandstone',
              'minecraft:camel ~ ~ ~ {Tame:1b,Health:40f,equipment:{saddle:{id:"minecraft:saddle",count:1}},drop_chances:{saddle:0.0f},'
              'attributes:[{id:"minecraft:max_health",base:40d},{id:"minecraft:movement_speed",base:0.16d}],',
              6, '2人で 乗れる。ダッシュで 大きく とびだす', True, 'particle minecraft:falling_dust{block_state:{id:"minecraft:sand"}} ~ ~0.3 ~ 0.4 0.1 0.4 0 2'),
    'bonehorse': ('ほねのうま', 'white', 'minecraft:bone_block',
                  'minecraft:skeleton_horse ~ ~ ~ {Tame:1b,Health:36f,equipment:{saddle:{id:"minecraft:saddle",count:1}},drop_chances:{saddle:0.0f},'
                  'attributes:[{id:"minecraft:max_health",base:36d},{id:"minecraft:movement_speed",base:0.4d},{id:"minecraft:jump_strength",base:1.0d}],',
                  8, 'いちばん 速い。水の中も へっちゃら', True, 'particle minecraft:soul ~ ~0.3 ~ 0.3 0.1 0.3 0.01 1'),
    'nautilus': ('うみのノーチラス', 'dark_aqua', 'minecraft:nautilus_shell',
                 'minecraft:nautilus ~ ~ ~ {equipment:{saddle:{id:"minecraft:saddle",count:1}},drop_chances:{saddle:0.0f},',
                 8, '海の 中を すいすい 泳ぐ', True, 'particle minecraft:bubble ~ ~0.5 ~ 0.4 0.3 0.4 0.02 4'),
    'whale': ('そらくじら', 'aqua', 'minecraft:ghast_tear',
              'minecraft:happy_ghast ~ ~ ~ {equipment:{body:{id:"minecraft:light_blue_harness",count:1}},drop_chances:{body:0.0f},'
              'attributes:[{id:"minecraft:flying_speed",base:0.09d}],',
              20, '空を とぶ 大きな くじら。4人まで 乗れる', False, 'particle minecraft:end_rod ~ ~-1 ~ 1.5 0.5 1.5 0.01 2'),
}


def whistle(k, snbt=False):
    nm, col, model, _, _, desc, _, _ = MOUNTS[k]
    if snbt:  # Offers の sell 用（components）
        return (f'{{id:"minecraft:carrot_on_a_stick",count:1,components:{{"minecraft:item_model":"{model}",'
                f'"minecraft:custom_name":{{text:"よびぶえ：{nm}",color:"{col}",bold:1b,italic:0b}},'
                f'"minecraft:lore":[{{text:"{desc}",color:"gray",italic:0b}},{{text:"手に持って 右クリックで よぶ",color:"dark_gray",italic:0b}}],'
                f'"minecraft:custom_data":{{tk_ride:1b,rid:"{k}"}},"minecraft:enchantment_glint_override":1b,"minecraft:unbreakable":{{}}}}}}')
    return (f'minecraft:carrot_on_a_stick[item_model="{model}",custom_name={{text:"よびぶえ：{nm}",color:"{col}",bold:true,italic:false}},'
            f'lore=[{{text:"{desc}",color:"gray",italic:false}},{{text:"手に持って 右クリックで よぶ",color:"dark_gray",italic:false}}],'
            f'custom_data={{tk_ride:1b,rid:"{k}"}},enchantment_glint_override=true,unbreakable={{}}]')


for k, (mname, col, model, summon, price, desc, owner, trail) in MOUNTS.items():
    fn(f'ride/give/{k}', [f'give @s {whistle(k)}',
                          f'tellraw @s {j([{"text": "》 よびぶえ：", "color": "gold"}, {"text": mname, "color": col, "bold": True}, {"text": " を 手に入れた！ 手に持って 右クリックで よべる。", "color": "white"}])}'])
    fn(f'ride/s/{k}', [f'summon {summon}Tags:["tk.mount","tk.newm","tk.m.{k}"],PersistenceRequired:1b,CustomNameVisible:1b,'
                       f'CustomName:{{text:"{mname}",color:"{col}",bold:true}}}}'] +
       (['data modify entity @e[tag=tk.newm,limit=1] Owner set from entity @s UUID'] if owner else []))
    fn(f'ride/trail/{k}', [f'{trail} force @a[distance=..48]'])
fn('ride/use', [
    'execute unless score @s tk.pid matches 1.. run function tsumiki:ride/newpid',
    'execute if score @s tk.cd matches 1.. run return run title @s actionbar {"text":"まだ よべない……","color":"gray"}',
    'execute if predicate tsumiki:riding run return run title @s actionbar {"text":"いまは 乗っている","color":"gray"}',
    'scoreboard players set @s tk.cd 30', 'tag @s add tk.rider',
    'execute as @e[tag=tk.mount] if score @s tk.pid = @a[tag=tk.rider,limit=1] tk.pid at @s run function tsumiki:ride/poof',
    '$execute at @s run function tsumiki:ride/s/$(rid)',
    'scoreboard players operation @e[tag=tk.newm] tk.pid = @s tk.pid',
    'ride @s mount @e[tag=tk.newm,limit=1]',
    'execute at @s run particle minecraft:poof ~ ~1 ~ 0.8 0.8 0.8 0.05 40 force',
    'execute at @s run particle minecraft:totem_of_undying ~ ~1 ~ 0.6 0.6 0.6 0.3 30 force',
    'playsound minecraft:item.goat_horn.sound.1 player @a ~ ~ ~ 0.6 1.4',
    'tag @e[tag=tk.newm] remove tk.newm', 'tag @s remove tk.rider'])
data(f'data/{NS}/predicate/riding.json', {'type': 'minecraft:entity_properties', 'entity': 'this',
                                          'predicate': {'minecraft:vehicle': {}}})
fn('ride/newpid', ['scoreboard players add #pid tk.flag 1', 'scoreboard players operation @s tk.pid = #pid tk.flag'])
fn('ride/poof', ['particle minecraft:poof ~ ~1 ~ 0.6 0.6 0.6 0.05 30 force', 'tp @s ~ -400 ~', 'kill @s'])
fn('ride/has_rider', ['execute on passengers if entity @s[type=minecraft:player] run return 1', 'return 0'])
fn('ride/tick', ['execute store result score #rr tk.tmp run function tsumiki:ride/has_rider',
                 'execute if score #rr tk.tmp matches 1 run scoreboard players set @s tk.t 0',
                 'execute if score #rr tk.tmp matches 0 run scoreboard players add @s tk.t 1'] +
   [f'execute if score #rr tk.tmp matches 1 if entity @s[tag=tk.m.{k}] run function tsumiki:ride/trail/{k}' for k in MOUNTS] + [
    'execute if score @s tk.t matches 240.. run function tsumiki:ride/poof'])
# 右クリック（にんじん棒）の 受けつけに 乗り物を 追加
use_key = f'data/{NS}/function/magic/use.mcfunction'
files[use_key] = files[use_key].replace(
    'execute unless items entity @s weapon.mainhand *[custom_data~{tk_spell:1b}] run return 0\n',
    ''.join(f'execute if items entity @s weapon.mainhand *[custom_data~{{tk_ride:1b,rid:"{k}"}}] run return run function tsumiki:ride/use {{rid:"{k}"}}\n' for k in MOUNTS) +
    'execute unless items entity @s weapon.mainhand *[custom_data~{tk_spell:1b}] run return 0\n')
assert 'ride/use' in files[use_key]

# ================================================================= あたらしい 敵
def leather(slot, color):
    return f'{slot}:{{id:"minecraft:leather_{"helmet" if slot == "head" else "chestplate"}",count:1,components:{{"minecraft:dyed_color":{color}}}}}'


MON2 = {
    'orc': ('minecraft:vindicator', nm('オークの戦士', 'dark_green') + eq(mainhand='iron_axe') + attrs(max_health=36, scale=1.25) + 'Health:36f,'),
    'scorpion': ('minecraft:cave_spider', nm('どくサソリ', 'gold') + attrs(max_health=26, scale=2.4) + 'Health:26f,'),
    'firespirit': ('minecraft:blaze', nm('ほのおの せいれい', 'red') + attrs(max_health=30) + 'Health:30f,'),
    'windspirit': ('minecraft:breeze', nm('かぜの せいれい', 'white') + attrs(max_health=30) + 'Health:30f,'),
    'witch': ('minecraft:witch', nm('くらやみの まじょ', 'dark_purple') + attrs(max_health=40) + 'Health:40f,'),
    'bigslime': ('minecraft:slime', nm('ジャイアントスライム', 'green') + 'Size:5,'),
    'icesoldier': ('minecraft:stray', nm('こおりの兵', 'aqua') + eq(mainhand='iron_sword', head='diamond_helmet') + attrs(max_health=30) + 'Health:30f,'),
    'snowman': ('minecraft:zombie', nm('ゆきだるま兵', 'white') + eq(head='carved_pumpkin', mainhand='snowball') +
                attrs(max_health=30, scale=1.2, spawn_reinforcements=0) + 'Health:30f,IsBaby:0b,CanPickUpLoot:0b,' + eff('fire_resistance')),
    'mummy': ('minecraft:husk', nm('ミイラ', 'yellow') + 'equipment:{' + leather('head', 15790320) + ',' + leather('chest', 15790320) + '},drop_chances:{head:0.0f,chest:0.0f},' +
              attrs(max_health=32, spawn_reinforcements=0) + 'Health:32f,IsBaby:0b,CanPickUpLoot:0b,'),
    'skrider': None,  # 下で 特別に つくる
}
for k, v in MON2.items():
    if v:
        typ, body = v
        fn(f'mon/s/{k}', [f'summon {typ} ~ ~ ~ {{{ENEMY_PREFIX}{body.rstrip(",")}}}',
                          'particle minecraft:portal ~ ~1 ~ 0.4 0.8 0.4 0.6 40 force @a[distance=..48]'])
fn('mon/s/skrider', [
    'summon minecraft:skeleton_horse ~ ~ ~ {Tags:["tk.seen"],Tame:1b,Passengers:[{id:"minecraft:skeleton",Tags:["tk.mon","tk.seen"],'
    'CustomNameVisible:1b,CustomName:{text:"ほねの騎兵",color:"white",bold:true},Health:30f,attributes:[{id:"minecraft:max_health",base:30d}],'
    'equipment:{mainhand:{id:"minecraft:bow",count:1},head:{id:"minecraft:iron_helmet",count:1},chest:{id:"minecraft:iron_chestplate",count:1}},'
    'drop_chances:{mainhand:0.0f,head:0.0f,chest:0.0f}}]}',
    'particle minecraft:soul ~ ~1 ~ 0.6 0.8 0.6 0.05 30 force @a[distance=..48]'])
addto('mon/convert', [
    'execute if entity @s[type=minecraft:zombie] if score #r tk.tmp matches 18..21 run return run function tsumiki:mon/swap {k:"orc"}',
    'execute if entity @s[type=minecraft:zombie] if score #r tk.tmp matches 22..23 run return run function tsumiki:mon/swap {k:"witch"}',
    'execute if entity @s[type=minecraft:skeleton] if score #r tk.tmp matches 16..19 run return run function tsumiki:mon/swap {k:"skrider"}',
    'execute if entity @s[type=minecraft:spider] if score #r tk.tmp matches 8..13 run return run function tsumiki:mon/swap {k:"scorpion"}',
    'execute if entity @s[type=minecraft:creeper] if score #r tk.tmp matches 13..15 run return run function tsumiki:mon/swap {k:"firespirit"}',
    'execute if entity @s[type=minecraft:creeper] if score #r tk.tmp matches 16..18 run return run function tsumiki:mon/swap {k:"windspirit"}',
    'execute if entity @s[type=minecraft:slime] if score #r tk.tmp matches 8..10 run return run function tsumiki:mon/swap {k:"bigslime"}'])
addto('mon/aura', [
    'execute if entity @s[type=minecraft:blaze] run particle minecraft:flame ~ ~1 ~ 0.4 0.6 0.4 0.01 4 force @a[distance=..32]',
    'execute if entity @s[type=minecraft:breeze] run particle minecraft:cloud ~ ~0.5 ~ 0.4 0.3 0.4 0.02 2 force @a[distance=..32]',
    'execute if entity @s[type=minecraft:witch] run particle minecraft:witch ~ ~1.2 ~ 0.4 0.6 0.4 0 3 force @a[distance=..32]',
    'execute if entity @s[type=minecraft:stray] run particle minecraft:snowflake ~ ~1 ~ 0.3 0.6 0.3 0.01 2 force @a[distance=..32]',
    'execute if entity @s[type=minecraft:cave_spider] run particle minecraft:dust{color:[0.9,0.7,0.1],scale:1.2} ~ ~0.4 ~ 0.6 0.2 0.6 0 2 force @a[distance=..32]'])
# 敵タグに ないもの（ほのおのせいれい 等）も 魔法の 対象に
ek = f'data/{NS}/tags/entity_type/enemies.json'
_et = json.loads(files[ek])
for t in ('blaze', 'breeze', 'witch', 'vindicator', 'cave_spider', 'slime', 'husk', 'stray', 'piglin', 'piglin_brute'):
    if not any(v['id'] == f'minecraft:{t}' for v in _et['values']):
        _et['values'].append({'id': f'minecraft:{t}', 'required': False})
files[ek] = json.dumps(_et, ensure_ascii=False, indent=2) + '\n'


# ================================================================= ボスを つくる 道具
def make_boss(k, summon, title, color, flag, exp, emer, tick, angry_hp, angry, reward):
    fn(f'boss2/{k}/spawn', [summon,
                            'particle minecraft:explosion_emitter ~ ~1 ~ 1 1 1 0 3 force', 'particle minecraft:end_rod ~ ~2 ~ 2 2 2 0.2 100 force',
                            'playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 1 1.1',
                            'title @a[distance=..40] times 10 60 20',
                            f'title @a[distance=..40] subtitle {j({"text": f"{title}が あらわれた！", "color": color})}',
                            f'title @a[distance=..40] title {j({"text": "ボスせんとう", "color": color, "bold": True})}'])
    fn(f'boss2/{k}/tick', ['scoreboard players add @s tk.t 1', 'scoreboard players add @s tk.t2 1'] + tick + [
        'execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health',
        f'execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..{angry_hp} run function tsumiki:boss2/{k}/angry'])
    fn(f'boss2/{k}/angry', ['tag @s add tk.angry', 'effect give @s minecraft:speed infinite 0 true', 'particle minecraft:angry_villager ~ ~3 ~ 1 1 1 0 20 force'] + angry)
    kill_adv(f'{k}_kill', f'tk.b.{k}', f'boss2/{k}/killed')
    fn(f'boss2/{k}/killed', [
        f'advancement revoke @s only tsumiki:{k}_kill',
        f'scoreboard players add @s tk.gain {exp}', f'give @s minecraft:emerald {emer}',
        'execute at @s run particle minecraft:totem_of_undying ~ ~2 ~ 2 2 2 0.6 200 force',
        'execute at @s run particle minecraft:firework ~ ~3 ~ 2 2 2 0.2 100 force',
        f'tellraw @a {j([{"selector": "@s", "color": "yellow"}, {"text": f" は {title}を たおした！", "color": "gold", "bold": True}])}',
        f'execute at @s run scoreboard players set @a[distance=..48] {flag} 1', f'scoreboard players set @s {flag} 1'] + reward + [
        'execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1'])
    addto('loop', [f'execute as @e[tag=tk.b.{k}] at @s run function tsumiki:boss2/{k}/tick'])


def boss_nbt(typ, k, name, color, hp, scale, extra, more_attrs=''):
    return (f'summon minecraft:{typ} ~ ~ ~ {{Tags:["tk.b.{k}","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,'
            f'CustomName:{{text:"{name}",color:"{color}",bold:true}},Health:{hp}f,'
            f'attributes:[{{id:"minecraft:max_health",base:{hp}d}},{{id:"minecraft:scale",base:{scale}d}},{{id:"minecraft:knockback_resistance",base:1d}},'
            f'{{id:"minecraft:follow_range",base:40d}},{{id:"minecraft:armor",base:8d}}{more_attrs}],{extra}}}')


def summon_near(mon, n=2):
    return [f'execute positioned ~{2 if i % 2 == 0 else -2} ~1 ~{i - 1} run function tsumiki:mon/s/{mon}' for i in range(n)]


# --- こおりの女王 セリシア
make_boss('ice', boss_nbt('stray', 'ice', 'こおりの女王 セリシア', 'aqua', 280, 2.4,
                          'equipment:{mainhand:{id:"minecraft:bow",count:1},head:{id:"minecraft:diamond_helmet",count:1}},drop_chances:{mainhand:0.0f,head:0.0f},'
                          'active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]'),
          'こおりの女王 セリシア', 'aqua', 'tk.ice', 350, 12, [
              'particle minecraft:snowflake ~ ~2 ~ 1 1.5 1 0.02 12 force @a[distance=..48]',
              'execute if score @s tk.t matches 5.. if entity @a[distance=..16,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:snowflake",q:"minecraft:end_rod",kind:"ice",n:22}',
              'execute if score @s tk.t matches 5.. run scoreboard players set @s tk.t 0',
              'execute if score @s tk.t2 matches 16 run function tsumiki:boss2/ice/blizzard',
              'execute if score @s tk.t2 matches 30.. run function tsumiki:boss2/ice/call'], 140, [
              f'tellraw @a[distance=..40] {j({"text": "セリシアが 天に 手を かざした！ つららが ふってくる！ 白い輪から はなれろ！", "color": "aqua", "bold": True})}'],
          ['give @s minecraft:diamond_boots[custom_name={text:"こおりのブーツ",color:"aqua",italic:false},enchantments={"minecraft:frost_walker":2,"minecraft:feather_falling":4}] 1'])
fn('boss2/ice/blizzard', [
    f'tellraw @a[distance=..32] {j({"text": "ふぶきが ふきあれる！", "color": "aqua"})}',
    'playsound minecraft:entity.breeze.wind_burst hostile @a[distance=..40] ~ ~ ~ 1 0.5',
    'execute at @a[distance=..20,gamemode=!creative,gamemode=!spectator] run particle minecraft:snowflake ~ ~1.5 ~ 2 1.5 2 0.2 150 force',
    'execute as @a[distance=..20,gamemode=!creative,gamemode=!spectator] run damage @s 3 minecraft:freeze by @e[tag=tk.b.ice,limit=1]',
    'effect give @a[distance=..20,gamemode=!creative,gamemode=!spectator] minecraft:slowness 4 2',
    'execute if entity @s[tag=tk.angry] at @a[distance=..24,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["tk.icicle"]}'])
fn('boss2/ice/call', ['scoreboard players set @s tk.t2 0',
                      'execute store result score #c tk.tmp if entity @e[tag=tk.mon,distance=..32]',
                      'execute if score #c tk.tmp matches 5.. run return 0'] + summon_near('icesoldier') + summon_near('snowman', 1) + [
    f'tellraw @a[distance=..32] {j({"text": "セリシアが こおりの兵を よびだした！", "color": "aqua"})}'])
fn('boss2/ice/icicle', ['scoreboard players add @s tk.t 1'] +
   [ln.replace('^', '~') for ln in ring('minecraft:dust{color:[0.9,0.97,1.0],scale:2.0}', 2.0, 0.15, 16)] + [
    'execute if score @s tk.t matches 26.. run function tsumiki:boss2/ice/icicle_hit'])
fn('boss2/ice/icicle_hit', column(['minecraft:snowflake', 'minecraft:end_rod'], h=12, zig=False) + [
    'particle minecraft:block{block_state:{id:"minecraft:packed_ice"}} ~ ~0.5 ~ 0.8 0.3 0.8 0 60 force',
    'playsound minecraft:block.glass.break hostile @a[distance=..32] ~ ~ ~ 1 0.6',
    'execute as @a[distance=..2.2,gamemode=!creative,gamemode=!spectator] run damage @s 8 minecraft:freeze by @e[tag=tk.b.ice,limit=1]',
    'kill @s'])

# --- ファラオ アンク
make_boss('pharaoh', boss_nbt('husk', 'pharaoh', 'ファラオ アンク', 'gold', 300, 2.3,
                              'IsBaby:0b,CanPickUpLoot:0b,equipment:{mainhand:{id:"minecraft:golden_spear",count:1},head:{id:"minecraft:golden_helmet",count:1},'
                              'chest:{id:"minecraft:golden_chestplate",count:1}},drop_chances:{mainhand:0.0f,head:0.0f,chest:0.0f}',
                              ',{id:"minecraft:attack_damage",base:9d},{id:"minecraft:spawn_reinforcements",base:0d}'),
          'ファラオ アンク', 'gold', 'tk.phar', 400, 14, [
              'particle minecraft:falling_dust{block_state:{id:"minecraft:sand"}} ~ ~3 ~ 1.2 1.2 1.2 0 8 force @a[distance=..48]',
              'particle minecraft:wax_on ~ ~3 ~ 0.6 0.6 0.6 0 2 force @a[distance=..48]',
              'execute if score @s tk.t matches 10.. run function tsumiki:boss2/pharaoh/sandstorm',
              'execute if score @s tk.t2 matches 26.. run function tsumiki:boss2/pharaoh/call'], 150, [
              f'tellraw @a[distance=..40] {j({"text": "ファラオの のろいが 王の間を つつむ！", "color": "gold", "bold": True})}',
              'effect give @a[distance=..24] minecraft:weakness 20 0', 'effect give @a[distance=..24] minecraft:hunger 20 1',
              'effect give @s minecraft:resistance infinite 0 true'] + summon_near('mummy', 3),
          ['give @s minecraft:totem_of_undying 1', 'give @s minecraft:gold_block 4'])
fn('boss2/pharaoh/sandstorm', [
    'scoreboard players set @s tk.t 0',
    f'tellraw @a[distance=..32] {j({"text": "すなあらしが まきおこる！", "color": "yellow"})}',
    'playsound minecraft:entity.husk.converted_to_zombie hostile @a[distance=..40] ~ ~ ~ 1 0.5',
    'playsound minecraft:weather.rain hostile @a[distance=..40] ~ ~ ~ 1 0.6',
    'execute at @a[distance=..16,gamemode=!creative,gamemode=!spectator] run particle minecraft:falling_dust{block_state:{id:"minecraft:sand"}} ~ ~1.5 ~ 2 1.5 2 0 200 force',
    'execute at @a[distance=..16,gamemode=!creative,gamemode=!spectator] run particle minecraft:cloud ~ ~1 ~ 2 1 2 0.2 40 force',
    'execute as @a[distance=..16,gamemode=!creative,gamemode=!spectator] run damage @s 4 minecraft:mob_attack by @e[tag=tk.b.pharaoh,limit=1]',
    'effect give @a[distance=..16,gamemode=!creative,gamemode=!spectator] minecraft:blindness 3 0'])
fn('boss2/pharaoh/call', ['scoreboard players set @s tk.t2 0',
                          'execute store result score #c tk.tmp if entity @e[tag=tk.mon,distance=..32]',
                          'execute if score #c tk.tmp matches 5.. run return 0'] + summon_near('mummy') + summon_near('scorpion', 1) + [
    f'tellraw @a[distance=..32] {j({"text": "ひつぎが ひらき、ミイラが はいだしてきた！", "color": "yellow"})}',
    'playsound minecraft:block.chest.open hostile @a[distance=..32] ~ ~ ~ 1 0.5'])

# --- かぜの王 テンペスト
make_boss('wind', boss_nbt('breeze', 'wind', 'かぜの王 テンペスト', 'white', 260, 3.0, 'active_effects:[{id:"minecraft:slow_falling",amplifier:0b,duration:-1,show_particles:0b}]'),
          'かぜの王 テンペスト', 'white', 'tk.wind', 450, 16, [
              'particle minecraft:cloud ~ ~2 ~ 1.5 1.5 1.5 0.05 10 force @a[distance=..64]',
              'particle minecraft:electric_spark ~ ~2.5 ~ 1 1 1 0.2 6 force @a[distance=..64]',
              'execute if score @s tk.t matches 8.. run function tsumiki:boss2/wind/gale',
              'execute if score @s tk.t2 matches 24.. run function tsumiki:boss2/wind/call',
              'execute if entity @s[tag=tk.angry] if score @s tk.t2 matches 12 run function tsumiki:mon/zerg_bolts'], 130, [
              f'tellraw @a[distance=..40] {j({"text": "テンペストが 雷雲を よんだ！ 青い輪から はなれろ！", "color": "white", "bold": True})}',
              'summon minecraft:lightning_bolt ~ ~ ~'],
          ['function tsumiki:ride/give/whale', 'give @s minecraft:trident[custom_name={text:"あらしのやり",color:"white",italic:false},enchantments={"minecraft:channeling":1,"minecraft:loyalty":3,"minecraft:impaling":3}] 1'])
fn('boss2/wind/gale', [
    'scoreboard players set @s tk.t 0',
    f'tellraw @a[distance=..32] {j({"text": "たつまきが まきあがる！", "color": "white"})}',
    'playsound minecraft:entity.breeze.wind_burst hostile @a[distance=..48] ~ ~ ~ 2 0.6',
    'execute at @a[distance=..12,gamemode=!creative,gamemode=!spectator] run particle minecraft:gust ~ ~1 ~ 1 1 1 0 6 force',
    'execute at @a[distance=..12,gamemode=!creative,gamemode=!spectator] run particle minecraft:cloud ~ ~ ~ 0.6 2 0.6 0.1 60 force',
    'execute as @a[distance=..12,gamemode=!creative,gamemode=!spectator] run damage @s 4 minecraft:mob_attack by @e[tag=tk.b.wind,limit=1]',
    'effect give @a[distance=..12,gamemode=!creative,gamemode=!spectator] minecraft:levitation 1 6'])
fn('boss2/wind/call', ['scoreboard players set @s tk.t2 0',
                       'execute store result score #c tk.tmp if entity @e[tag=tk.mon,distance=..32]',
                       'execute if score #c tk.tmp matches 4.. run return 0'] + summon_near('windspirit') + [
    f'tellraw @a[distance=..32] {j({"text": "テンペストが かぜの せいれいを よびだした！", "color": "white"})}'])

# ================================================================= あたらしい ダンジョン（構造物）
NEWSPOT = {}
# --- 5. こおりの城
IW, IH = 35, 24
ic = Tpl(IW, IH, IW, 55)
ic.fill(0, 1, 0, IW - 1, IH - 1, IW - 1, 'air')
ic.fill(0, 0, 0, IW - 1, 0, IW - 1, lambda x, y, z: 'packed_ice' if ic.r.random() < 0.5 else 'snow_block')
ic.box(0, 1, 0, IW - 1, 6, IW - 1, lambda x, y, z: 'blue_ice' if ic.r.random() < 0.2 else 'packed_ice')
for i in range(0, IW, 2):
    for (x, z) in ((i, 0), (i, IW - 1), (0, i), (IW - 1, i)):
        ic.set(x, 7, z, 'packed_ice')
ic.fill(15, 1, IW - 1, 19, 4, IW - 1, 'air')
for (cx, cz) in ((2, 2), (IW - 3, 2), (2, IW - 3), (IW - 3, IW - 3)):  # とがった塔
    for y in range(1, 19):
        r = 2 if y < 10 else 1 if y < 15 else 0
        ic.fill(cx - r, y, cz - r, cx + r, y, cz + r, 'blue_ice' if y % 4 else 'sea_lantern')
    ic.set(cx, 19, cz, 'end_rod')
# 中央の城（王の間）
ic.box(9, 1, 6, 25, 10, 22, lambda x, y, z: 'packed_ice' if (x + y + z) % 5 else 'blue_ice')
ic.fill(9, 11, 6, 25, 11, 22, 'packed_ice')
ic.fill(11, 12, 8, 23, 12, 20, 'blue_ice')
ic.fill(14, 13, 11, 20, 13, 17, 'packed_ice')
ic.fill(10, 0, 7, 24, 0, 21, lambda x, y, z: 'blue_ice' if (x + z) % 2 else 'polished_diorite')
for x in (12, 22):
    for z in (9, 13, 17):
        ic.fill(x, 1, z, x, 10, z, 'blue_ice'); ic.set(x, 5, z, 'sea_lantern')
for y in (1, 2, 3, 4):
    for x in range(15, 20):
        ic.set(x, y, 22, 'air')
for x in range(10, 25, 3):
    ic.set(x, 4, 6, 'light_blue_stained_glass')
    if not 15 <= x <= 19:
        ic.set(x, 4, 22, 'light_blue_stained_glass')
ic.fill(15, 1, 7, 19, 1, 8, 'diamond_block'); ic.set(17, 2, 7, 'quartz_stairs[facing=south]')
ic.chest(13, 1, 7, 'south', 'chests/ice'); ic.chest(21, 1, 7, 'south', 'chests/ice')
for _ in range(25):  # 氷の像・雪
    x, z = ic.r.randint(2, IW - 3), ic.r.randint(24, IW - 3)
    if ic.get(x, 1, z) == 'air':
        ic.set(x, 1, z, 'snow[layers=2]')
for (x, z) in ((6, 28), (28, 28), (6, 12), (28, 12)):
    ic.fill(x, 1, z, x, 3, z, 'packed_ice'); ic.set(x, 4, z, 'sea_lantern')
ic.spot(17, 1, 28, 'wave_ice'); ic.spot(5, 1, 20, 'wave_ice'); ic.spot(29, 1, 20, 'wave_ice'); ic.spot(17, 1, 18, 'wave_ice')
ic.spot(17, 1, 12, 'boss_ice')
structure('icecastle', ic, ['snowy_plains', 'snowy_taiga', 'ice_spikes', 'snowy_slopes', 'grove', 'frozen_peaks'], 40, 14, 59021337, -1)

# --- 6. 砂漠の 大ピラミッド
PW, PH = 39, 22
py = Tpl(PW, PH, PW, 66)
py.fill(0, 1, 0, PW - 1, PH - 1, PW - 1, 'air')
py.fill(0, 0, 0, PW - 1, 0, PW - 1, 'sandstone')
for y in range(0, 20):
    s = y
    if s > PW // 2:
        break
    def pst(x, yy, z, s=s):
        edge = x in (s, PW - 1 - s) or z in (s, PW - 1 - s)
        if edge and yy % 4 == 2:
            return 'cut_sandstone'
        return 'smooth_sandstone' if edge else 'sandstone'
    py.fill(s, y, s, PW - 1 - s, y, PW - 1 - s, pst)
py.set(19, 20, 19, 'gold_block')
py.fill(9, 1, 9, 29, 7, 29, 'air')                     # 大広間
py.fill(9, 0, 9, 29, 0, 29, lambda x, y, z: 'orange_terracotta' if (x + z) % 4 == 0 else 'cut_sandstone')
for x in (11, 15, 23, 27):
    for z in (11, 17, 23):
        py.fill(x, 1, z, x, 7, z, 'chiseled_sandstone')
        py.set(x + (1 if x < 19 else -1), 1, z, 'lantern')
py.fill(17, 1, 30, 21, 4, 37, 'air')                   # 入口の通路
py.fill(17, 0, 30, 21, 0, 37, 'cut_sandstone')
for z in range(31, 38, 3):
    py.set(17, 2, z, 'lantern'); py.set(21, 2, z, 'lantern')
py.fill(16, 5, 37, 22, 6, 38, 'chiseled_sandstone')
py.fill(18, 5, 38, 20, 5, 38, 'blue_terracotta')
py.fill(15, 1, 3, 23, 5, 8, 'air')                     # 宝物庫
py.fill(17, 1, 8, 21, 3, 8, 'air')
py.fill(15, 0, 3, 23, 0, 8, 'yellow_terracotta')
py.fill(16, 1, 4, 22, 1, 4, 'gold_block')
py.chest(17, 1, 5, 'south', 'chests/desert'); py.chest(21, 1, 5, 'south', 'chests/desert'); py.chest(19, 1, 6, 'south', 'chests/desert')
py.fill(2, 1, 17, 8, 4, 21, 'air'); py.fill(30, 1, 17, 36, 4, 21, 'air')   # 左右の 墓室
py.fill(8, 1, 18, 9, 3, 20, 'air'); py.fill(29, 1, 18, 30, 3, 20, 'air')
for x in (3, 5, 7, 31, 33, 35):
    py.set(x, 1, 21, 'decorated_pot')
py.spot(19, 1, 34, 'wave_desert'); py.spot(5, 1, 19, 'wave_desert'); py.spot(33, 1, 19, 'wave_desert'); py.spot(19, 1, 22, 'wave_desert')
py.spot(19, 1, 15, 'boss_pharaoh')
structure('pyramid', py, ['desert', 'badlands', 'eroded_badlands'], 40, 14, 23119871, -1)

# --- 7. てんくうの塔
TWW, THH = 15, 66
tw = Tpl(TWW, THH, TWW, 77)
c = 7
for x in range(TWW):
    for z in range(TWW):
        d = math.hypot(x - c, z - c)
        for y in range(0, 64):
            fl = y % 7 == 0
            if d <= 6.4:
                if d > 5.4:
                    win = (y % 7 in (3, 4)) and ((x + z) % 4 == 0)
                    tw.set(x, y, z, 'light_blue_stained_glass' if win else ('quartz_bricks' if y % 7 else 'cyan_terracotta'))
                else:
                    tw.set(x, y, z, ('smooth_quartz' if (x + z) % 2 else 'polished_diorite') if fl else 'air')
for k in range(9):  # はしごと 床の穴
    y0 = 7 * k
    lz, f, wz = (2, 'south', 1) if k % 2 == 0 else (12, 'north', 13)
    for y in range(y0 + 1, y0 + 8):
        tw.set(7, y, lz, f'ladder[facing={f}]')
    if k < 8:
        tw.set(7, y0 + 7, lz, f'ladder[facing={f}]')
    tw.set(6, y0 + 6, c, 'lantern[hanging=true]'); tw.set(8, y0 + 6, c, 'lantern[hanging=true]')
tw.fill(7, 1, 13, 7, 2, 14, 'air'); tw.fill(7, 1, 14, 7, 2, 14, 'air')
tw.set(7, 1, 12, 'air'); tw.set(7, 2, 12, 'air')
for y in range(1, 8):
    tw.set(7, y, 2, 'ladder[facing=south]')
for x in range(TWW):  # 屋上
    for z in range(TWW):
        d = math.hypot(x - c, z - c)
        if 5.4 < d <= 6.4 and (x + z) % 2 == 0:
            tw.set(x, 64, z, 'quartz_bricks')
            tw.set(x, 65, z, 'end_rod')
tw.set(7, 56, 12, 'ladder[facing=north]')
for k in (1, 3, 5, 7):
    tw.spot(7, 7 * k + 1, 7, 'wave_tower')
tw.chest(3, 7 * 4 + 1, 7, 'east', 'chests/tower'); tw.chest(11, 7 * 6 + 1, 7, 'west', 'chests/tower'); tw.chest(7, 57, 5, 'south', 'chests/tower')
tw.spot(7, 57, 7, 'boss_wind')
structure('tower', tw, ['plains', 'meadow', 'windswept_hills', 'savanna', 'cherry_grove', 'forest', 'sunflower_plains', 'birch_forest'], 44, 16, 90873411, -1)

# --- しかけ（マーカー）と 魔物の むれ
WAVES2 = {
    'ice': [('icesoldier', 'snowman', 'icesoldier'), ('snowman', 'snowman', 'icesoldier'), ('icesoldier', 'icesoldier')],
    'desert': [('mummy', 'mummy', 'scorpion'), ('mummy', 'scorpion', 'scorpion'), ('mummy', 'mummy', 'mummy')],
    'tower': [('windspirit', 'windspirit'), ('windspirit', 'ghost', 'ghost'), ('firespirit', 'windspirit'), ('knight', 'windspirit', 'ghost')]}
go2 = []
for w, sets in WAVES2.items():
    lines = ['execute store result score #r tk.tmp run random value 1..%d' % len(sets)]
    for i, s in enumerate(sets):
        fn(f'spot/{w}_{i}', [f'execute positioned ~{(n - 1) * 1.5} ~ ~{(n % 2) * 1.5} run function tsumiki:mon/s/{m}' for n, m in enumerate(s)])
        lines.append(f'execute if score #r tk.tmp matches {i + 1} run function tsumiki:spot/{w}_{i}')
    fn(f'spot/wave_{w}', lines + ['particle minecraft:large_smoke ~ ~1 ~ 1.5 0.5 1.5 0.05 60 force',
                                  'playsound minecraft:entity.evoker.prepare_summon hostile @a[distance=..24] ~ ~ ~ 1 0.9',
                                  f'tellraw @a[distance=..16] {j({"text": "魔物の むれが あらわれた！", "color": "red"})}'])
    fn(f'spot/do/wave_{w}', ['execute unless entity @a[distance=..9,gamemode=!spectator] run return 0', f'function tsumiki:spot/wave_{w}', 'kill @s'])
    go2.append(f'execute if entity @s[tag=tk.sp.wave_{w}] run return run function tsumiki:spot/do/wave_{w}')
for b in ('ice', 'pharaoh', 'wind'):
    fn(f'spot/do/boss_{b}', ['execute unless entity @a[distance=..12,gamemode=!spectator] run return 0', f'function tsumiki:boss2/{b}/spawn', 'kill @s'])
    go2.append(f'execute if entity @s[tag=tk.sp.boss_{b}] run return run function tsumiki:spot/do/boss_{b}')
fn('npc/make/rancher', [
    'summon minecraft:villager ~ ~ ~ {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,'
    'CustomName:{text:"牧場主 ハンナ",color:"gold",bold:true},Tags:["tk.townnpc","tk.n.rancher"],'
    'VillagerData:{profession:"minecraft:shepherd",type:"minecraft:plains",level:5},VillagerDataFinalized:1b,Xp:250,'
    'Offers:{Recipes:[' + ','.join(f'{{buy:{{id:"minecraft:emerald",count:{MOUNTS[k][4]}}},sell:{whistle(k, True)},maxUses:9999,rewardExp:0b,xp:0,priceMultiplier:0.0f}}'
                                   for k in MOUNTS) + ']}}',
    'execute as @e[type=minecraft:villager,tag=tk.townnpc,distance=..0.5] at @s run tp @s ~ ~ ~ facing entity @p',
    'particle minecraft:happy_villager ~ ~1 ~ 0.4 0.8 0.4 0 10'])
fn('spot/do/npc_rancher', ['execute unless entity @a[distance=..40,gamemode=!spectator] run return 0', 'function tsumiki:npc/make/rancher', 'kill @s'])
go2.append('execute if entity @s[tag=tk.sp.npc_rancher] run return run function tsumiki:spot/do/npc_rancher')
addto('spot/go', go2)

# --- 宝箱
LOOT2 = {
    'ice': [pool((4, 6), it('minecraft:diamond', (1, 3), 5), it('minecraft:emerald', (3, 8), 8), it('minecraft:blue_ice', (4, 12), 6),
                 it('minecraft:book', 1, 5, ENCH), it('minecraft:golden_apple', 1, 2), it('minecraft:potion', (1, 2), 5, HERB, 'やくそう', 'green'),
                 it('minecraft:snowball', 16, 3, nm='こおりの つぶて', col='aqua'))],
    'desert': [pool((5, 8), it('minecraft:gold_ingot', (3, 8), 10), it('minecraft:gold_nugget', (8, 24), 8, nm='ファラオの金貨', col='gold'),
                    it('minecraft:diamond', (1, 3), 4), it('minecraft:emerald', (4, 10), 8), it('minecraft:book', 1, 5, ENCH),
                    it('minecraft:enchanted_golden_apple', 1, 1), it('minecraft:lapis_lazuli', (6, 16), 4))],
    'tower': [pool((3, 6), it('minecraft:emerald', (3, 8), 8), it('minecraft:diamond', (1, 2), 4), it('minecraft:wind_charge', (4, 12), 6),
                   it('minecraft:feather', (4, 10), 4), it('minecraft:book', 1, 5, ENCH), it('minecraft:golden_apple', 1, 2),
                   it('minecraft:phantom_membrane', (1, 4), 3)),
              pool(1, {'type': 'minecraft:empty', 'weight': 2}, map_entry('ancient', 1))],
}
for k, pools in LOOT2.items():
    data(f'data/{NS}/loot_table/chests/{k}.json', {'type': 'minecraft:chest', 'pools': pools})

# --- 地図
MAPS.update({
    'icecastle': ('こおりの城への地図', 'aqua', 'minecraft:mansion', 1),
    'pyramid': ('大ピラミッドへの地図', 'gold', 'minecraft:desert_pyramid', 1),
    'tower': ('てんくうの塔への地図', 'white', 'minecraft:target_point', 1)})
for k in ('icecastle', 'pyramid', 'tower'):
    nm_, col, deco, zoom = MAPS[k]
    data(f'data/{NS}/loot_table/map/{k}.json', {'type': 'minecraft:command', 'pools': [{'rolls': 1, 'entries': [map_entry(k, 1)]}]})
    fn(f'map/give/{k}', [
        f'execute store result score #got tk.tmp run loot give @s loot {NS}:map/{k}',
        f'execute if score #got tk.tmp matches 0 run tellraw @s {j({"text": "……近くには 見つからなかったようだ。（地図をもらえなかった）", "color": "gray"})}',
        'execute if score #got tk.tmp matches 0 run return fail',
        f'tellraw @s {j([{"text": "》 ", "color": "gold"}, {"text": nm_, "color": col, "bold": True}, {"text": " を 手に入れた！", "color": "white"}])}',
        'playsound minecraft:item.book.page_turn player @s ~ ~ ~ 1 1', 'return 1'])
dialog('map', {'text': '地図屋', 'color': 'aqua', 'bold': True},
       'コンパ「どこへでも 案内するよ。地図を 手に持てば、しるしの 場所が わかるのさ。」',
       [({'text': '宝の地図（エメラルド 3）', 'color': 'gold'}, '赤い バツじるしを 掘ってみよう', '/trigger tk.shop set 2'),
        ({'text': 'まものの巣への地図（エメラルド 5）', 'color': 'red'}, '地下ダンジョン。奥に 巣の主 オーガ', '/trigger tk.shop set 3'),
        ({'text': '古代都市への地図（エメラルド 10）', 'color': 'light_purple'}, 'ねむれる 古代王の 都', '/trigger tk.shop set 4'),
        ({'text': 'こおりの城への地図（エメラルド 8）', 'color': 'aqua'}, '雪国の 城。こおりの女王 セリシア', '/trigger tk.shop set 7'),
        ({'text': '大ピラミッドへの地図（エメラルド 8）', 'color': 'yellow'}, '砂漠の 王墓。ファラオ アンク', '/trigger tk.shop set 8'),
        ({'text': 'てんくうの塔への地図（エメラルド 12）', 'color': 'white'}, '9階だての 塔。かぜの王 テンペスト', '/trigger tk.shop set 9'),
        ({'text': 'べつの 交易の町への地図（エメラルド 2）', 'color': 'green'}, 'ほかの 町を さがす', '/trigger tk.shop set 5')])
addto('shop/use', [
    'execute if score #s tk.tmp matches 7 run return run function tsumiki:shop/map {k:"icecastle",n:8}',
    'execute if score #s tk.tmp matches 8 run return run function tsumiki:shop/map {k:"pyramid",n:8}',
    'execute if score #s tk.tmp matches 9 run return run function tsumiki:shop/map {k:"tower",n:12}',
    'execute if score #s tk.tmp matches 15..17 run return run function tsumiki:shop/remap2'])
REMAP2 = {15: (13, 'icecastle'), 16: (14, 'pyramid'), 17: (15, 'tower')}
fn('shop/remap2', [f'execute unless entity @e[type=minecraft:villager,tag=tk.elder,distance=..8] run return run {FAR}'] + [
    f'execute if score #s tk.tmp matches {v} if score @s tk.q matches {q} run return run function tsumiki:map/give/{k}' for v, (q, k) in REMAP2.items()])
addto('elder/remind_q', [
    f'execute if score @s tk.q matches {q} run tellraw @s {j([{"text": "　"}, {"text": "[地図を もう一度 もらう]", "color": "gold", "click_event": {"action": "run_command", "command": f"/trigger tk.shop set {v}"}}])}'
    for v, (q, k) in REMAP2.items()])

# --- 入ったときの あいさつ
for k, (title, sub, col) in {
    'icecastle': ('こおりの城', '女王セリシアの 住む 永遠の 冬', 'aqua'),
    'pyramid': ('砂漠の 大ピラミッド', 'ファラオが ねむる 王墓', 'gold'),
    'tower': ('てんくうの塔', '9階の 屋上に かぜの王が いる', 'white')}.items():
    data(f'data/{NS}/advancement/visit_{k}.json', {
        'criteria': {'v': {'trigger': 'minecraft:location', 'conditions': {'player': {
            'type': 'minecraft:entity_properties', 'entity': 'this', 'predicate': {'minecraft:location': {'structures': f'{NS}:{k}'}}}}}},
        'rewards': {'function': f'{NS}:place/{k}'}})
    fn(f'place/{k}', ['title @s times 10 70 20', f'title @s subtitle {j({"text": sub, "color": "white"})}',
                      f'title @s title {j({"text": title, "color": col, "bold": True})}',
                      'playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 0.8'])

# ================================================================= つなぎこみ
new2 = [('tk.ice', 'dummy'), ('tk.phar', 'dummy'), ('tk.wind', 'dummy'), ('tk.pid', 'dummy')]
for n_, c_ in new2:
    objs.append((n_, c_, None))
addto('load', [f'scoreboard objectives add {n_} {c_}' for n_, c_ in new2] + ['scoreboard players set #8 tk.const 8'])
addto('tick', ['execute as @e[type=minecraft:marker,tag=tk.tornado] at @s run function tsumiki:magic/tornado_tick',
               'execute as @e[type=minecraft:marker,tag=tk.icicle] at @s run function tsumiki:boss2/ice/icicle'])
addto('loop', ['execute as @e[tag=tk.pet] at @s run function tsumiki:pet/tick',
               'execute as @e[tag=tk.mount] at @s run function tsumiki:ride/tick'])
addto('player/init', ['scoreboard players set @s tk.ice 0', 'scoreboard players set @s tk.phar 0', 'scoreboard players set @s tk.wind 0',
                      'execute unless score @s tk.pid matches 1.. run function tsumiki:ride/newpid'])
files[rm_key] = files[rm_key].replace('tag @s remove tk.init\n', 'tag @s remove tk.init\n' + ''.join(
    f'advancement revoke @s only tsumiki:visit_{k}\n' for k in ('icecastle', 'pyramid', 'tower')))
lines = files[hp_key].rstrip('\n').split('\n')
lines[-1:-1] = [info('・あたらしい 役職：まものつかい（けものを よぶ）・とうぞく（かげぬい・ぬすむ）・りゅうきし（竜の 炎）'),
                info('・乗り物：町の 牧場主から「よびぶえ」を 買って 右クリック（うま・らくだ・ほねのうま・ノーチラス・空とぶ そらくじら）'),
                info('・ダンジョン：こおりの城・砂漠の大ピラミッド・てんくうの塔 も 世界の どこかに ある')]
files[hp_key] = '\n'.join(lines) + '\n'
files[un_key] = files[un_key].replace('kill @e[tag=tk.townnpc]\n', 'kill @e[tag=tk.townnpc]\nkill @e[tag=tk.pet]\nkill @e[tag=tk.mount]\nkill @e[tag=tk.tornado]\nkill @e[tag=tk.icicle]\n')
files[un_key] = files[un_key].replace('tag @a remove tk.init\n', 'tag @a remove tk.init\n' + ''.join(f'scoreboard objectives remove {n_}\n' for n_, _ in new2), 1)
