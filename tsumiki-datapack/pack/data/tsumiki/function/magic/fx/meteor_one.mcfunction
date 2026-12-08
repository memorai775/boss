scoreboard players set #ms tk.tmp 0
execute positioned ~7 ~18 ~4 facing entity @s feet run function tsumiki:magic/fx/meteor_trail
particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force
particle minecraft:flame ~ ~0.5 ~ 0.4 0.3 0.4 0.3 120 force
particle minecraft:lava ~ ~ ~ 1 0.3 1 0 20 force
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 1 0.7
execute as @e[type=#tsumiki:enemies,distance=..3] run function tsumiki:magic/hurt with storage tsumiki:tmp p
