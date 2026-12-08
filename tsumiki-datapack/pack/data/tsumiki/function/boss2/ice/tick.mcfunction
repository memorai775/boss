scoreboard players add @s tk.t 1
scoreboard players add @s tk.t2 1
particle minecraft:snowflake ~ ~2 ~ 1 1.5 1 0.02 12 force @a[distance=..48]
execute if score @s tk.t matches 5.. if entity @a[distance=..16,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:snowflake",q:"minecraft:end_rod",kind:"ice",n:22}
execute if score @s tk.t matches 5.. run scoreboard players set @s tk.t 0
execute if score @s tk.t2 matches 16 run function tsumiki:boss2/ice/blizzard
execute if score @s tk.t2 matches 30.. run function tsumiki:boss2/ice/call
execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health
execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..140 run function tsumiki:boss2/ice/angry
