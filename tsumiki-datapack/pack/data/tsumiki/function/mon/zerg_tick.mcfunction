particle minecraft:soul_fire_flame ~ ~3 ~ 0.8 1.4 0.8 0.02 6 force @a[distance=..48]
particle minecraft:sculk_soul ~ ~1 ~ 1 0.2 1 0.02 2 force @a[distance=..48]
scoreboard players add @s tk.t 1
scoreboard players add @s tk.t2 1
execute if score @s tk.t matches 6 if entity @a[distance=..14,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:soul_fire_flame",q:"minecraft:sculk_soul",kind:"soul",n:22}
execute if score @s tk.t matches 6.. run scoreboard players set @s tk.t 0
execute if score @s tk.t2 matches 24.. run function tsumiki:mon/zerg_call
execute if entity @s[tag=tk.angry] if score @s tk.t2 matches 12 run function tsumiki:mon/zerg_bolts
execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health
execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..160 run function tsumiki:mon/zerg_angry
