scoreboard players add @s tk.t 1
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~2.20 ~0.15 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~2.03 ~0.15 ~0.84 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~1.56 ~0.15 ~1.56 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~0.84 ~0.15 ~2.03 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~0.00 ~0.15 ~2.20 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-0.84 ~0.15 ~2.03 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-1.56 ~0.15 ~1.56 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-2.03 ~0.15 ~0.84 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-2.20 ~0.15 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-2.03 ~0.15 ~-0.84 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-1.56 ~0.15 ~-1.56 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-0.84 ~0.15 ~-2.03 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~-0.00 ~0.15 ~-2.20 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~0.84 ~0.15 ~-2.03 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~1.56 ~0.15 ~-1.56 0 0 0 0 1 force
particle minecraft:dust{color:[1.0,0.1,0.0],scale:2.0} ~2.03 ~0.15 ~-0.84 0 0 0 0 1 force
execute if score @s tk.t matches 30.. run function tsumiki:dragon/rain_hit
