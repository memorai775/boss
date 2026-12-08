particle minecraft:explosion ~ ~ ~ 0.6 0.6 0.6 0 5 force
particle minecraft:flame ~ ~ ~ 0.2 0.2 0.2 0.25 90 force
particle minecraft:lava ~ ~ ~ 0.6 0.6 0.6 0 14 force
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 0.8 1.4
execute as @e[type=#tsumiki:enemies,distance=..2.8] run function tsumiki:magic/hurt with storage tsumiki:tmp p
