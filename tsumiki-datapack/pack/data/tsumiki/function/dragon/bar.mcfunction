execute unless entity @e[type=minecraft:phantom,tag=tk.dragon] run return run bossbar set tsumiki:dragon visible false
execute as @e[type=minecraft:phantom,tag=tk.dragon,limit=1] at @s run function tsumiki:dragon/bar_here
