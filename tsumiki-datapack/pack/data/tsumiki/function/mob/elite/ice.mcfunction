tag @s add tk.elite
tag @s add tk.e.ice
data merge entity @s {CustomName:{text:"こおりの射手",color:"aqua",bold:true},CustomNameVisible:1b}
attribute @s minecraft:max_health base set 36
attribute @s minecraft:scale base set 1.25
data merge entity @s {Health:36f}
effect give @s minecraft:fire_resistance infinite 0 true
item replace entity @s armor.head with minecraft:diamond_helmet
particle minecraft:totem_of_undying ~ ~1 ~ 0.4 0.8 0.4 0.3 20
