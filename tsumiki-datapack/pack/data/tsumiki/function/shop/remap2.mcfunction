execute unless entity @e[type=minecraft:villager,tag=tk.elder,distance=..8] run return run tellraw @s {"text":"お店の 人の 近くで えらんでね。","color":"gray"}
execute if score #s tk.tmp matches 15 if score @s tk.q matches 13 run return run function tsumiki:map/give/icecastle
execute if score #s tk.tmp matches 16 if score @s tk.q matches 14 run return run function tsumiki:map/give/pyramid
execute if score #s tk.tmp matches 17 if score @s tk.q matches 15 run return run function tsumiki:map/give/tower
