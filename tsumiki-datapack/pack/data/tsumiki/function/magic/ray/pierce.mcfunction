scoreboard players add #st tk.tmp 1
particle minecraft:crit ~ ~ ~ 0.05 0.05 0.05 0.1 4 force
particle minecraft:enchanted_hit ~ ~ ~ 0 0 0 0.05 2 force
particle minecraft:end_rod ~ ~ ~ 0 0 0 0 1 force
execute as @e[type=#tsumiki:enemies,distance=..1.4,tag=!tk.hit] run function tsumiki:magic/pierce_hit
execute unless block ~ ~ ~ #tsumiki:passable run return run function tsumiki:magic/hit/pierce
execute if score #st tk.tmp matches 56.. run return run function tsumiki:magic/hit/pierce
execute positioned ^ ^ ^0.7 run function tsumiki:magic/ray/pierce
