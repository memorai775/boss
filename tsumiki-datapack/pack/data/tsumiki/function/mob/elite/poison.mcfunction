tag @s add tk.elite
tag @s add tk.e.poison
data merge entity @s {CustomName:{text:"どくぐもの女王",color:"dark_green",bold:true},CustomNameVisible:1b}
attribute @s minecraft:max_health base set 60
attribute @s minecraft:scale base set 2.2
data merge entity @s {Health:60f}
effect give @s minecraft:fire_resistance infinite 0 true
particle minecraft:totem_of_undying ~ ~1 ~ 0.4 0.8 0.4 0.3 20
