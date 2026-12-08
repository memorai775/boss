function tsumiki:magic/power {base:7}
playsound minecraft:entity.blaze.shoot player @a ~ ~ ~ 1 1.1
scoreboard players set #st tk.tmp 0
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/fire
