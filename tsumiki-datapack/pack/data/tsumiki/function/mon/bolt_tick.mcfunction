scoreboard players add @s tk.t 1
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~2.00 ~0.15 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~1.85 ~0.15 ~0.77 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~1.41 ~0.15 ~1.41 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~0.77 ~0.15 ~1.85 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~0.00 ~0.15 ~2.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-0.77 ~0.15 ~1.85 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-1.41 ~0.15 ~1.41 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-1.85 ~0.15 ~0.77 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-2.00 ~0.15 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-1.85 ~0.15 ~-0.77 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-1.41 ~0.15 ~-1.41 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-0.77 ~0.15 ~-1.85 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~-0.00 ~0.15 ~-2.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~0.77 ~0.15 ~-1.85 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~1.41 ~0.15 ~-1.41 0 0 0 0 1 force
particle minecraft:dust{color:[0.2,0.7,1.0],scale:2.0} ~1.85 ~0.15 ~-0.77 0 0 0 0 1 force
execute if score @s tk.t matches 26.. run summon minecraft:lightning_bolt ~ ~ ~
execute if score @s tk.t matches 26.. run kill @s
