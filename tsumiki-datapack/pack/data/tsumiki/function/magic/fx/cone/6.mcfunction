particle minecraft:flame ~ ~ ~ 0.80 0.80 0.80 0.03 12 force
particle minecraft:lava ~ ~ ~ 0.68 0.68 0.68 0 1 force
execute as @e[type=#tsumiki:enemies,distance=..2.3,tag=!tk.hit] run function tsumiki:magic/fx/cone_hit
execute unless block ~ ~ ~ #tsumiki:passable run return 0
execute positioned ^ ^ ^0.9 run function tsumiki:magic/fx/cone/7
