execute as @e[type=minecraft:zombie,tag=tk.golem] at @s run function tsumiki:boss/tick
scoreboard players remove @a[scores={tk.cd=1..}] tk.cd 1
execute as @a[scores={tk.use=1..}] at @s anchored eyes run function tsumiki:magic/use
execute as @e[type=minecraft:marker,tag=tk.rain] at @s run function tsumiki:dragon/rain_tick
execute as @e[type=minecraft:marker,tag=tk.bolt] at @s run function tsumiki:mon/bolt_tick
execute as @e[type=minecraft:marker,tag=tk.tornado] at @s run function tsumiki:magic/tornado_tick
execute as @e[type=minecraft:marker,tag=tk.icicle] at @s run function tsumiki:boss2/ice/icicle
