execute positioned ^ ^ ^-1 run tp @a[tag=tk.caster] ~ ~ ~
particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force
particle minecraft:flame ~ ~0.5 ~ 1.5 0.3 1.5 0.2 120 force
particle minecraft:soul_fire_flame ~3.00 ~0.2 ~0.00 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~2.90 ~0.2 ~0.78 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~2.60 ~0.2 ~1.50 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~2.12 ~0.2 ~2.12 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~1.50 ~0.2 ~2.60 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~0.78 ~0.2 ~2.90 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~0.00 ~0.2 ~3.00 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-0.78 ~0.2 ~2.90 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-1.50 ~0.2 ~2.60 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-2.12 ~0.2 ~2.12 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-2.60 ~0.2 ~1.50 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-2.90 ~0.2 ~0.78 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-3.00 ~0.2 ~0.00 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-2.90 ~0.2 ~-0.78 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-2.60 ~0.2 ~-1.50 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-2.12 ~0.2 ~-2.12 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-1.50 ~0.2 ~-2.60 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-0.78 ~0.2 ~-2.90 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~-0.00 ~0.2 ~-3.00 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~0.78 ~0.2 ~-2.90 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~1.50 ~0.2 ~-2.60 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~2.12 ~0.2 ~-2.12 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~2.60 ~0.2 ~-1.50 0 0 0 0 1 force
particle minecraft:soul_fire_flame ~2.90 ~0.2 ~-0.78 0 0 0 0 1 force
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 1 0.7
playsound minecraft:entity.ender_dragon.growl player @a ~ ~ ~ 0.6 1.4
execute as @e[type=#tsumiki:enemies,distance=..4] run function tsumiki:magic/fx/stampede_hit
