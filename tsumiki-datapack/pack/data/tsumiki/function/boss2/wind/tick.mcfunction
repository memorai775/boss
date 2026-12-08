scoreboard players add @s tk.t 1
scoreboard players add @s tk.t2 1
particle minecraft:cloud ~ ~2 ~ 1.5 1.5 1.5 0.05 10 force @a[distance=..64]
particle minecraft:electric_spark ~ ~2.5 ~ 1 1 1 0.2 6 force @a[distance=..64]
execute if score @s tk.t matches 8.. run function tsumiki:boss2/wind/gale
execute if score @s tk.t2 matches 24.. run function tsumiki:boss2/wind/call
execute if entity @s[tag=tk.angry] if score @s tk.t2 matches 12 run function tsumiki:mon/zerg_bolts
execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health
execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..130 run function tsumiki:boss2/wind/angry
