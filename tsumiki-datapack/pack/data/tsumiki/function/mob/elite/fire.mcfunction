tag @s add tk.elite
tag @s add tk.e.fire
data merge entity @s {CustomName:{text:"ほのおの騎士",color:"gold",bold:true},CustomNameVisible:1b}
attribute @s minecraft:max_health base set 44
attribute @s minecraft:scale base set 1.35
data merge entity @s {Health:44f}
effect give @s minecraft:fire_resistance infinite 0 true
item replace entity @s armor.head with minecraft:golden_helmet
item replace entity @s armor.chest with minecraft:golden_chestplate
item replace entity @s weapon.mainhand with minecraft:golden_sword
particle minecraft:totem_of_undying ~ ~1 ~ 0.4 0.8 0.4 0.3 20
