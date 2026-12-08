particle minecraft:flame ~ ~ ~ 1.09 1.09 1.09 0.03 15 force
particle minecraft:lava ~ ~ ~ 0.94 0.94 0.94 0 1 force
execute as @e[type=#tsumiki:enemies,distance=..3.1,tag=!tk.hit] run function tsumiki:magic/fx/cone_hit
execute unless block ~ ~ ~ #tsumiki:passable run return 0
execute positioned ^ ^ ^0.9 run function tsumiki:magic/fx/cone/10
