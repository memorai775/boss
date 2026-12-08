function tsumiki:magic/power {base:13}
scoreboard players set #st tk.tmp 0
playsound minecraft:entity.generic.explode player @a ~ ~ ~ 1 0.5
execute at @s anchored feet rotated ~ 0 positioned ^ ^ ^1.5 run function tsumiki:magic/fx/quake
tag @e[type=#tsumiki:enemies] remove tk.hit
