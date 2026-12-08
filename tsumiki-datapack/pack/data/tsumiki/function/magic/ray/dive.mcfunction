scoreboard players add #st tk.tmp 1
particle minecraft:flame ~ ~ ~ 0.1 0.1 0.1 0.01 4 force
particle minecraft:soul_fire_flame ~ ~ ~ 0.05 0.05 0.05 0 2 force
execute if entity @e[type=#tsumiki:enemies,distance=..1.3] run return run function tsumiki:magic/hit/dive
execute unless block ~ ~ ~ #tsumiki:passable run return run function tsumiki:magic/hit/dive
execute if score #st tk.tmp matches 20.. run return run function tsumiki:magic/hit/dive
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/dive
