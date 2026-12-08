execute unless score @s tk.jobsel matches 1..7 run return run scoreboard players set @s tk.jobsel 0
execute if score @s tk.job = @s tk.jobsel run return run scoreboard players set @s tk.jobsel 0
scoreboard players operation @s tk.job = @s tk.jobsel
scoreboard players set @s tk.jobsel 0
clear @s *[custom_data~{tk_spell:1b}]
function tsumiki:job/apply
execute if score @s tk.job matches 1 run function tsumiki:job/give/1
execute if score @s tk.job matches 2 run function tsumiki:job/give/2
execute if score @s tk.job matches 3 run function tsumiki:job/give/3
execute if score @s tk.job matches 4 run function tsumiki:job/give/4
execute if score @s tk.job matches 5 run function tsumiki:job/give/5
execute if score @s tk.job matches 6 run function tsumiki:job/give/6
execute if score @s tk.job matches 7 run function tsumiki:job/give/7
scoreboard players operation @s tk.mp = @s tk.mpmax
title @s times 10 50 20
execute if score @s tk.job matches 1 run function tsumiki:job/chosen/1
execute if score @s tk.job matches 2 run function tsumiki:job/chosen/2
execute if score @s tk.job matches 3 run function tsumiki:job/chosen/3
execute if score @s tk.job matches 4 run function tsumiki:job/chosen/4
execute if score @s tk.job matches 5 run function tsumiki:job/chosen/5
execute if score @s tk.job matches 6 run function tsumiki:job/chosen/6
execute if score @s tk.job matches 7 run function tsumiki:job/chosen/7
particle minecraft:totem_of_undying ~ ~1 ~ 0.5 1 0.5 0.5 80
particle minecraft:end_rod ~ ~1 ~ 0.3 1.2 0.3 0.1 40
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.2
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 0.8
