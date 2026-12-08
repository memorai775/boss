function tsumiki:magic/power {base:7}
scoreboard players set #st tk.tmp 0
particle minecraft:large_smoke ~ ~1 ~ 0.3 0.6 0.3 0.02 30 force
playsound minecraft:entity.enderman.teleport player @a ~ ~ ~ 1 1.4
execute anchored feet rotated ~ 0 positioned ^ ^ ^1 run function tsumiki:magic/fx/blink
tag @e[type=#tsumiki:enemies] remove tk.hit
