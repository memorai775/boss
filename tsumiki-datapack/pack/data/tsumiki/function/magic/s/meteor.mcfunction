function tsumiki:magic/power {base:16}
playsound minecraft:entity.wither.shoot player @a ~ ~ ~ 1 0.6
title @a[distance=..40] subtitle {"text":"空から 炎が ふりそそぐ！","color":"gold"}
title @a[distance=..40] title ""
scoreboard players set #st tk.tmp 0
execute positioned ^ ^ ^1 run function tsumiki:magic/ray/meteor
