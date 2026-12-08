attribute @s minecraft:armor modifier remove tsumiki:job_armor
attribute @s minecraft:attack_speed modifier remove tsumiki:job_aspd
attribute @s minecraft:attack_damage modifier remove tsumiki:job_atk
attribute @s minecraft:max_health modifier remove tsumiki:job_hp
attribute @s minecraft:knockback_resistance modifier remove tsumiki:job_kb
attribute @s minecraft:movement_speed modifier remove tsumiki:job_speed
scoreboard players set @s tk.mpmax 0
execute if score @s tk.job matches 1 run function tsumiki:job/attr/1
execute if score @s tk.job matches 2 run function tsumiki:job/attr/2
execute if score @s tk.job matches 3 run function tsumiki:job/attr/3
execute if score @s tk.job matches 4 run function tsumiki:job/attr/4
execute if score @s tk.job matches 5 run function tsumiki:job/attr/5
execute if score @s tk.job matches 6 run function tsumiki:job/attr/6
execute if score @s tk.job matches 7 run function tsumiki:job/attr/7
scoreboard players operation #t tk.tmp = @s tk.lv
scoreboard players operation #t tk.tmp *= #2 tk.const
execute if score @s tk.job matches 1.. run scoreboard players operation @s tk.mpmax += #t tk.tmp
