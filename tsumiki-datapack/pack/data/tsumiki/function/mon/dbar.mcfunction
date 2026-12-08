scoreboard players set #b tk.tmp 0
execute as @a[gamemode=!spectator] at @s as @e[tag=tk.dboss,distance=..40,limit=1,sort=nearest] run function tsumiki:mon/dbar_here
execute if score #b tk.tmp matches 0 run bossbar set tsumiki:dboss visible false
