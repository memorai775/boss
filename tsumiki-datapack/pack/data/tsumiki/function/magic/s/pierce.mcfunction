function tsumiki:magic/power {base:8}
playsound minecraft:entity.arrow.shoot player @a ~ ~ ~ 1 0.6
playsound minecraft:entity.firework_rocket.blast player @a ~ ~ ~ 0.6 1.4
scoreboard players set #st tk.tmp 0
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/pierce
tag @e[type=#tsumiki:enemies] remove tk.hit
