execute if entity @e[type=minecraft:zombie,tag=tk.golem] run return 0
execute at @e[type=minecraft:villager,tag=tk.npc,limit=1] positioned ~24 ~ ~ positioned over motion_blocking_no_leaves run return run function tsumiki:boss/summon_here
execute at @s positioned ~20 ~ ~ positioned over motion_blocking_no_leaves run function tsumiki:boss/summon_here
