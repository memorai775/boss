scoreboard players operation @s tk.exp += @s tk.gain
title @s actionbar [{"text":"+","color":"green"},{"score":{"name":"@s","objective":"tk.gain"},"color":"green"},{"text":" けいけんち","color":"green"}]
playsound minecraft:entity.experience_orb.pickup player @s ~ ~ ~ 0.4 1.4
scoreboard players set @s tk.gain 0
function tsumiki:exp/check
