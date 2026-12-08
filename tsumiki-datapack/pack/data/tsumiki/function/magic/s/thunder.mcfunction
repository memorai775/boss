function tsumiki:magic/power {base:12}
playsound minecraft:entity.evoker.cast_spell player @a ~ ~ ~ 1 1.2
scoreboard players set #st tk.tmp 0
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/thunder
