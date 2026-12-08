scoreboard players add #ms tk.tmp 1
particle minecraft:flame ~ ~ ~ 0.25 0.25 0.25 0.02 10 force
particle minecraft:large_smoke ~ ~ ~ 0.2 0.2 0.2 0.01 3 force
particle minecraft:lava ~ ~ ~ 0 0 0 0 1 force
execute if score #ms tk.tmp matches ..21 positioned ^ ^ ^1 run function tsumiki:magic/fx/meteor_trail
