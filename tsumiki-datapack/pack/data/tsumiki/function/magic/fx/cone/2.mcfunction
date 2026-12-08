particle minecraft:flame ~ ~ ~ 0.41 0.41 0.41 0.03 8 force
particle minecraft:lava ~ ~ ~ 0.35 0.35 0.35 0 1 force
execute as @e[type=#tsumiki:enemies,distance=..1.2,tag=!tk.hit] run function tsumiki:magic/fx/cone_hit
execute unless block ~ ~ ~ #tsumiki:passable run return 0
execute positioned ^ ^ ^0.9 run function tsumiki:magic/fx/cone/3
