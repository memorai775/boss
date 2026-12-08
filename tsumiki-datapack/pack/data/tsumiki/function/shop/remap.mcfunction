execute unless entity @e[type=minecraft:villager,tag=tk.elder,distance=..8] run return run tellraw @s {"text":"お店の 人の 近くで えらんでね。","color":"gray"}
execute if score #s tk.tmp matches 11 if score @s tk.q matches 9 run return run function tsumiki:map/give/town
execute if score #s tk.tmp matches 12 if score @s tk.q matches 10 run return run function tsumiki:map/give/treasure
execute if score #s tk.tmp matches 13 if score @s tk.q matches 11 run return run function tsumiki:map/give/dungeon
execute if score #s tk.tmp matches 14 if score @s tk.q matches 12 run return run function tsumiki:map/give/ancient
