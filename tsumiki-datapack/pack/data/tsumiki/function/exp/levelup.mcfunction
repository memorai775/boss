scoreboard players operation @s tk.exp -= @s tk.need
scoreboard players add @s tk.lv 1
function tsumiki:exp/apply
effect give @s minecraft:instant_health 1 4 true
title @s times 5 40 15
title @s subtitle [{"text":"レベル "},{"score":{"name":"@s","objective":"tk.lv"}},{"text":" に 上がった！"}]
title @s title {"text":"レベルアップ！","color":"gold","bold":true}
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は レベル "},{"score":{"name":"@s","objective":"tk.lv"}},{"text":" に 上がった！"}]
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 0.4 0.8 0.4 0.3 40
function tsumiki:job/apply
function tsumiki:job/unlock
function tsumiki:exp/check
