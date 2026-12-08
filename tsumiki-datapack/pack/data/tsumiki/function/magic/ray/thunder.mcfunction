scoreboard players add #st tk.tmp 1
particle minecraft:electric_spark ~ ~ ~ 0.05 0.05 0.05 0.3 4 force
execute if entity @e[type=#tsumiki:enemies,distance=..1.3] run return run function tsumiki:magic/hit/thunder
execute unless block ~ ~ ~ #tsumiki:passable run return run function tsumiki:magic/hit/thunder
execute if score #st tk.tmp matches 40.. run return run function tsumiki:magic/hit/thunder
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/thunder
