summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
summon minecraft:marker ~ ~ ~ {Tags:["tk.met"]}
spreadplayers ~ ~ 1 4 false @e[type=minecraft:marker,tag=tk.met]
execute at @e[type=minecraft:marker,tag=tk.met] run function tsumiki:magic/fx/arrow_one
kill @e[type=minecraft:marker,tag=tk.met]
execute as @e[type=#tsumiki:enemies,distance=..5] run function tsumiki:magic/hurt with storage tsumiki:tmp p
playsound minecraft:entity.arrow.hit player @a ~ ~ ~ 1 0.8
playsound minecraft:entity.firework_rocket.large_blast player @a ~ ~ ~ 0.6 1.2
