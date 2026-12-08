particle minecraft:snowflake ~ ~1 ~ 0.35 0.6 0.35 0.01 6 force @a[distance=..48]
particle minecraft:end_rod ~ ~1.5 ~ 0.3 0.4 0.3 0 1 force @a[distance=..48]
scoreboard players add @s tk.t 1
execute if score @s tk.t matches 8.. if entity @a[distance=..9,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:snowflake",q:"minecraft:end_rod",kind:"ice",n:12}
