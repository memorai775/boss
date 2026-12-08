scoreboard players set @s tk.t2 0
execute store result score #c tk.tmp if entity @e[tag=tk.mon,distance=..32]
execute if score #c tk.tmp matches 5.. run return 0
execute positioned ~2 ~1 ~-1 run function tsumiki:mon/s/icesoldier
execute positioned ~-2 ~1 ~0 run function tsumiki:mon/s/icesoldier
execute positioned ~2 ~1 ~-1 run function tsumiki:mon/s/snowman
tellraw @a[distance=..32] {"text":"セリシアが こおりの兵を よびだした！","color":"aqua"}
