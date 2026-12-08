execute unless entity @e[type=minecraft:zombie,tag=tk.golem] run return run bossbar set tsumiki:golem visible false
execute as @e[type=minecraft:zombie,tag=tk.golem,limit=1] at @s run function tsumiki:boss/bar_here
