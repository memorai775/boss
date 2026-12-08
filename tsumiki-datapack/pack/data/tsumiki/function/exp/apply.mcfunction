scoreboard players operation #h tk.tmp = @s tk.lv
scoreboard players remove #h tk.tmp 1
execute store result storage tsumiki:tmp a.hp int 1 run scoreboard players get #h tk.tmp
execute store result storage tsumiki:tmp a.atk double 0.2 run scoreboard players get #h tk.tmp
attribute @s minecraft:max_health modifier remove tsumiki:level_hp
attribute @s minecraft:attack_damage modifier remove tsumiki:level_atk
function tsumiki:exp/apply_m with storage tsumiki:tmp a
