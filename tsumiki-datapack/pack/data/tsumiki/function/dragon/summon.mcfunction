execute if entity @e[type=minecraft:phantom,tag=tk.dragon] run return 0
execute at @e[type=minecraft:villager,tag=tk.npc,limit=1] positioned ~ ~30 ~-20 run return run function tsumiki:dragon/summon_here
execute at @s positioned ~ ~30 ~-20 run function tsumiki:dragon/summon_here
