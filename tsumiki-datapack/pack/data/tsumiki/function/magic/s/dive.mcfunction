function tsumiki:magic/power {base:12}
playsound minecraft:entity.ender_dragon.flap player @a ~ ~ ~ 1 1
particle minecraft:cloud ~ ~0.2 ~ 0.6 0.2 0.6 0.1 30 force
scoreboard players set #st tk.tmp 0
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/dive
