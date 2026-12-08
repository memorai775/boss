function tsumiki:magic/power {base:15}
playsound minecraft:entity.player.attack.crit player @a ~ ~ ~ 1 1.2
scoreboard players set #st tk.tmp 0
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/steal
