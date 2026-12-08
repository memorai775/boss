particle minecraft:flame ~ ~ ~ 3 1 3 0.03 30 force @a[distance=..128]
particle minecraft:large_smoke ~ ~ ~ 2.5 1 2.5 0.02 6 force @a[distance=..128]
scoreboard players add @s tk.t 1
execute if score @s tk.t matches 6 if entity @a[distance=..40,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:flame",q:"minecraft:soul_fire_flame",kind:"dragon",n:50}
execute if score @s tk.t matches 6 run scoreboard players set @s tk.t 7
scoreboard players add @s tk.t2 1
execute if score @s tk.t2 matches 20.. run function tsumiki:dragon/firerain
execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health
execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..180 run function tsumiki:dragon/angry
execute if score @s tk.t matches 12.. run scoreboard players set @s tk.t 0
