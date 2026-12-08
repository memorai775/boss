summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
spreadplayers ~ ~ 1 5 false @e[type=minecraft:marker,tag=tk.met]
execute as @e[type=minecraft:marker,tag=tk.met] at @s run function tsumiki:magic/fx/meteor_one
kill @e[type=minecraft:marker,tag=tk.met]
particle minecraft:explosion_emitter ~ ~ ~ 1 0 1 0 3 force
execute as @e[type=#tsumiki:enemies,distance=..6] run function tsumiki:magic/hurt with storage tsumiki:tmp p
