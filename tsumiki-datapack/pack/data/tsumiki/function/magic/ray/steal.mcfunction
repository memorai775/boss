scoreboard players add #st tk.tmp 1
particle minecraft:enchanted_hit ~ ~ ~ 0 0 0 0.05 2 force
execute if entity @e[type=#tsumiki:enemies,distance=..1.3] run return run function tsumiki:magic/hit/steal
execute unless block ~ ~ ~ #tsumiki:passable run return run function tsumiki:magic/hit/steal
execute if score #st tk.tmp matches 6.. run return run function tsumiki:magic/hit/steal
execute positioned ^ ^ ^0.8 run function tsumiki:magic/ray/steal
