particle minecraft:flame ~ ~ ~ 0.31 0.31 0.31 0.03 7 force
particle minecraft:lava ~ ~ ~ 0.26 0.26 0.26 0 1 force
execute as @e[type=#tsumiki:enemies,distance=..0.9,tag=!tk.hit] run function tsumiki:magic/fx/cone_hit
execute unless block ~ ~ ~ #tsumiki:passable run return 0
execute positioned ^ ^ ^0.9 run function tsumiki:magic/fx/cone/2
