particle minecraft:flame ~ ~ ~ 0.60 0.60 0.60 0.03 10 force
particle minecraft:lava ~ ~ ~ 0.52 0.52 0.52 0 1 force
execute as @e[type=#tsumiki:enemies,distance=..1.7,tag=!tk.hit] run function tsumiki:magic/fx/cone_hit
execute unless block ~ ~ ~ #tsumiki:passable run return 0
execute positioned ^ ^ ^0.9 run function tsumiki:magic/fx/cone/5
