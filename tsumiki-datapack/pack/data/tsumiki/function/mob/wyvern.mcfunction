particle minecraft:flame ~ ~ ~ 1.2 0.4 1.2 0.02 8 force @a[distance=..96]
particle minecraft:large_smoke ~ ~ ~ 1 0.3 1 0.01 2 force @a[distance=..96]
scoreboard players add @s tk.t 1
execute if score @s tk.t matches 8.. if entity @a[distance=..22,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:flame",q:"minecraft:lava",kind:"fire",n:28}
