scoreboard players set @s tk.t2 0
execute store result score #c tk.tmp if entity @e[tag=tk.mon,distance=..32]
execute if score #c tk.tmp matches 5.. run return 0
execute positioned ~2 ~1 ~-1 run function tsumiki:mon/s/mummy
execute positioned ~-2 ~1 ~0 run function tsumiki:mon/s/mummy
execute positioned ~2 ~1 ~-1 run function tsumiki:mon/s/scorpion
tellraw @a[distance=..32] {"text":"ひつぎが ひらき、ミイラが はいだしてきた！","color":"yellow"}
playsound minecraft:block.chest.open hostile @a[distance=..32] ~ ~ ~ 1 0.5
