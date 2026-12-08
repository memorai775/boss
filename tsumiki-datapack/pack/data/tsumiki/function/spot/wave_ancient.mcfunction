execute store result score #r tk.tmp run random value 1..3
execute if score #r tk.tmp matches 1 run function tsumiki:spot/ancient_0
execute if score #r tk.tmp matches 2 run function tsumiki:spot/ancient_1
execute if score #r tk.tmp matches 3 run function tsumiki:spot/ancient_2
particle minecraft:large_smoke ~ ~1 ~ 1.5 0.5 1.5 0.05 60 force
playsound minecraft:entity.evoker.prepare_summon hostile @a[distance=..24] ~ ~ ~ 1 0.9
tellraw @a[distance=..16] {"text":"魔物の むれが あらわれた！","color":"red"}
