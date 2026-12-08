scoreboard players set #wy tk.t 0
execute store result score #time tk.tmp run time query minecraft:day
execute unless score #time tk.tmp matches 13000..23000 run return 0
execute as @a[gamemode=!spectator] at @s if predicate tsumiki:sky run function tsumiki:mob/wyvern_try
