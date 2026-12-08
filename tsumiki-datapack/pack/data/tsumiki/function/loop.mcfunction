schedule function tsumiki:loop 10t replace
execute as @a[tag=!tk.init] at @s run function tsumiki:player/init
function tsumiki:exp/kills
execute as @a[scores={tk.gain=1..}] at @s run function tsumiki:exp/gain
execute as @e[type=minecraft:player,scores={tk.death=1..}] run function tsumiki:player/respawn
scoreboard players enable @a tk.status
scoreboard players enable @a tk.help
execute as @a[scores={tk.status=1..}] run function tsumiki:player/status
execute as @a[scores={tk.help=1..}] run function tsumiki:player/help
execute as @a[scores={tk.intro=1,tk.ready=0}] at @s run function tsumiki:quest/check
execute as @e[type=minecraft:slime,tag=!tk.seen] run function tsumiki:mob/slime
execute at @e[type=minecraft:villager,tag=tk.npc] if entity @a[distance=..48,scores={tk.ready=1}] run particle minecraft:happy_villager ~ ~2.4 ~ 0.25 0.2 0.25 0 4
execute at @e[type=minecraft:villager,tag=tk.npc] if entity @a[distance=..48,scores={tk.intro=0}] run particle minecraft:happy_villager ~ ~2.4 ~ 0.25 0.2 0.25 0 4
function tsumiki:boss/bar
