scoreboard players add #st tk.tmp 1
particle minecraft:portal ~ ~1 ~ 0.2 0.5 0.2 0.5 8 force
particle minecraft:smoke ~ ~1 ~ 0.1 0.4 0.1 0 4 force
execute as @e[type=#tsumiki:enemies,distance=..1.8,tag=!tk.hit] run function tsumiki:magic/fx/blink_hit
execute unless block ^ ^ ^1 #tsumiki:passable run return run function tsumiki:magic/fx/blink_end
execute unless block ^ ^1 ^1 #tsumiki:passable run return run function tsumiki:magic/fx/blink_end
execute if score #st tk.tmp matches 8.. run return run function tsumiki:magic/fx/blink_end
execute positioned ^ ^ ^1 run function tsumiki:magic/fx/blink
