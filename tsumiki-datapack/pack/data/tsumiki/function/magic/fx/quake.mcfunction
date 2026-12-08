scoreboard players add #st tk.tmp 1
particle minecraft:block{block_state:{Name:"minecraft:dirt"}} ~ ~0.2 ~ 0.6 0.2 0.6 0 40 force
particle minecraft:explosion ~ ~0.3 ~ 0.2 0 0.2 0 1 force
particle minecraft:lava ~ ~0.2 ~ 0.4 0 0.4 0 2 force
execute as @e[type=#tsumiki:enemies,distance=..2.2,tag=!tk.hit] run function tsumiki:magic/fx/quake_hit
execute if score #st tk.tmp matches ..11 positioned ^ ^ ^1 run function tsumiki:magic/fx/quake
