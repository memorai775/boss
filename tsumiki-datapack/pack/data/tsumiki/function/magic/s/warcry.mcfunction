effect give @s minecraft:strength 15 0 true
effect give @s minecraft:resistance 15 0 true
execute as @e[type=#tsumiki:enemies,distance=..12] at @s run function tsumiki:magic/fx/cry_one
particle minecraft:sonic_boom ~ ~1 ~ 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~3.00 ~0.5 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~2.90 ~0.5 ~0.78 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~2.60 ~0.5 ~1.50 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~2.12 ~0.5 ~2.12 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~1.50 ~0.5 ~2.60 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~0.78 ~0.5 ~2.90 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~0.00 ~0.5 ~3.00 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-0.78 ~0.5 ~2.90 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-1.50 ~0.5 ~2.60 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-2.12 ~0.5 ~2.12 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-2.60 ~0.5 ~1.50 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-2.90 ~0.5 ~0.78 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-3.00 ~0.5 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-2.90 ~0.5 ~-0.78 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-2.60 ~0.5 ~-1.50 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-2.12 ~0.5 ~-2.12 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-1.50 ~0.5 ~-2.60 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-0.78 ~0.5 ~-2.90 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~-0.00 ~0.5 ~-3.00 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~0.78 ~0.5 ~-2.90 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~1.50 ~0.5 ~-2.60 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~2.12 ~0.5 ~-2.12 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~2.60 ~0.5 ~-1.50 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.45,0.0],scale:2.0} ~2.90 ~0.5 ~-0.78 0 0 0 0 1 force
playsound minecraft:entity.ravager.roar player @a ~ ~ ~ 1 1.1
