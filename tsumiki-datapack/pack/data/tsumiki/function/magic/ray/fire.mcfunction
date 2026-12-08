scoreboard players add #st tk.tmp 1
particle minecraft:flame ~ ~ ~ 0.08 0.08 0.08 0.02 6 force
particle minecraft:small_flame ~ ~ ~ 0.15 0.15 0.15 0.01 3 force
particle minecraft:lava ~ ~ ~ 0 0 0 0 1 force
execute if entity @e[type=#tsumiki:enemies,distance=..1.3] run return run function tsumiki:magic/hit/fire
execute unless block ~ ~ ~ #tsumiki:passable run return run function tsumiki:magic/hit/fire
execute if score #st tk.tmp matches 48.. run return run function tsumiki:magic/hit/fire
execute positioned ^ ^ ^0.7 run function tsumiki:magic/ray/fire
