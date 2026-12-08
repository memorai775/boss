scoreboard players add #st tk.tmp 1
particle minecraft:crit ~ ~ ~ 0 0 0 0 1 force
execute if entity @e[type=#tsumiki:enemies,distance=..1.3] run return run function tsumiki:magic/hit/rain
execute unless block ~ ~ ~ #tsumiki:passable run return run function tsumiki:magic/hit/rain
execute if score #st tk.tmp matches 36.. run return run function tsumiki:magic/hit/rain
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/rain
