particle minecraft:flame ~ ~ ~ 1.19 1.19 1.19 0.03 16 force
particle minecraft:lava ~ ~ ~ 1.02 1.02 1.02 0 1 force
execute as @e[type=#tsumiki:enemies,distance=..3.4,tag=!tk.hit] run function tsumiki:magic/fx/cone_hit
