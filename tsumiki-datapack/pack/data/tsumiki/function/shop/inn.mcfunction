execute unless entity @e[type=minecraft:villager,tag=tk.n.inn,distance=..8] run return run tellraw @s {"text":"お店の 人の 近くで えらんでね。","color":"gray"}
scoreboard players set #p tk.tmp 2
execute unless function tsumiki:shop/pay run return run tellraw @s {"text":"エメラルドが たりない……。","color":"red"}
effect give @s minecraft:instant_health 1 10 true
effect give @s minecraft:saturation 1 10 true
effect give @s minecraft:regeneration 30 1 true
scoreboard players operation @s tk.mp = @s tk.mpmax
spawnpoint @s ~ ~ ~
execute store result score #time tk.tmp run time query minecraft:day
execute if score #time tk.tmp matches 12500.. run time set 0
title @s times 20 60 20
title @s title {"text":"おはようございます","color":"yellow"}
title @s subtitle {"text":"ぐっすり 眠って HPも MPも 元どおり！","color":"white"}
playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 0.8
playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1.2
playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.6
tellraw @s {"text":"（この 宿屋が 復活地点に なった）","color":"gray"}
