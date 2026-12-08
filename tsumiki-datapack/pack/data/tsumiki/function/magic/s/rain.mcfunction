function tsumiki:magic/power {base:9}
playsound minecraft:entity.arrow.shoot player @a ~ ~ ~ 1 0.5
scoreboard players set #st tk.tmp 0
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/rain
