particle minecraft:dust{color:[0.3,0.9,0.2],scale:1.5} ~ ~0.6 ~ 0.6 0.3 0.6 0 6 force @a[distance=..48]
particle minecraft:item_slime ~ ~0.5 ~ 0.6 0.2 0.6 0 2 force @a[distance=..48]
scoreboard players add @s tk.t 1
execute if score @s tk.t matches 8.. if entity @a[distance=..9,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:item_slime",q:"minecraft:dust{color:[0.3,0.9,0.2],scale:1.5}",kind:"poison",n:12}
