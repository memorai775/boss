function tsumiki:magic/power {base:14}
execute as @e[type=#tsumiki:enemies,distance=..10] at @s run function tsumiki:magic/fx/holy_one
particle minecraft:end_rod ~ ~1 ~ 1 1 1 0.2 60 force
playsound minecraft:block.beacon.power_select player @a ~ ~ ~ 1 1.6
playsound minecraft:entity.firework_rocket.twinkle player @a ~ ~ ~ 1 1
