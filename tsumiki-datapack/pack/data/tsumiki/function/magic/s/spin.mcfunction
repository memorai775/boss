function tsumiki:magic/power {base:7}
execute as @e[type=#tsumiki:enemies,distance=..4.2] run function tsumiki:magic/hurt with storage tsumiki:tmp p
particle minecraft:crit ~ ~1 ~ 2 0.4 2 0.3 60 force
particle minecraft:sweep_attack ~2.60 ~1 ~0.00 0 0 0 0 1 force
particle minecraft:sweep_attack ~2.34 ~1 ~1.13 0 0 0 0 1 force
particle minecraft:sweep_attack ~1.62 ~1 ~2.03 0 0 0 0 1 force
particle minecraft:sweep_attack ~0.58 ~1 ~2.53 0 0 0 0 1 force
particle minecraft:sweep_attack ~-0.58 ~1 ~2.53 0 0 0 0 1 force
particle minecraft:sweep_attack ~-1.62 ~1 ~2.03 0 0 0 0 1 force
particle minecraft:sweep_attack ~-2.34 ~1 ~1.13 0 0 0 0 1 force
particle minecraft:sweep_attack ~-2.60 ~1 ~0.00 0 0 0 0 1 force
particle minecraft:sweep_attack ~-2.34 ~1 ~-1.13 0 0 0 0 1 force
particle minecraft:sweep_attack ~-1.62 ~1 ~-2.03 0 0 0 0 1 force
particle minecraft:sweep_attack ~-0.58 ~1 ~-2.53 0 0 0 0 1 force
particle minecraft:sweep_attack ~0.58 ~1 ~-2.53 0 0 0 0 1 force
particle minecraft:sweep_attack ~1.62 ~1 ~-2.03 0 0 0 0 1 force
particle minecraft:sweep_attack ~2.34 ~1 ~-1.13 0 0 0 0 1 force
playsound minecraft:entity.player.attack.sweep player @a ~ ~ ~ 1 0.8
playsound minecraft:entity.player.attack.strong player @a ~ ~ ~ 1 0.8
