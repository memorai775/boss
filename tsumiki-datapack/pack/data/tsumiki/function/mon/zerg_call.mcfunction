scoreboard players set @s tk.t2 0
execute store result score #c tk.tmp if entity @e[type=minecraft:vex,tag=tk.mon,distance=..32]
execute if score #c tk.tmp matches 6.. run return 0
execute positioned ~2 ~2 ~ run function tsumiki:mon/s/ghost
execute positioned ~-2 ~2 ~ run function tsumiki:mon/s/ghost
tellraw @a[distance=..32] {"text":"ゼルグが 亡霊を よびだした！","color":"dark_aqua"}
playsound minecraft:entity.evoker.prepare_summon hostile @a[distance=..48] ~ ~ ~ 1 0.6
