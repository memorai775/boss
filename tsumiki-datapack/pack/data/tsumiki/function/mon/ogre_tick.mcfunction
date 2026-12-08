particle minecraft:angry_villager ~ ~4 ~ 0.6 0.3 0.6 0 1 force @a[distance=..32]
scoreboard players add @s tk.t 1
execute if score @s tk.t matches 8 run tellraw @a[distance=..24] {"text":"オーガが オノを 大きく ふりかぶった！ はなれろ！","color":"red"}
execute if score @s tk.t matches 8 run effect give @s minecraft:slowness 2 5 true
execute if score @s tk.t matches 8..10 run particle minecraft:dust{color:[1.0,0.2,0.0],scale:2.0} ~ ~0.2 ~ 3 0 3 0 50 force @a[distance=..32]
execute if score @s tk.t matches 11.. run function tsumiki:mon/ogre_slam
execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health
execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..100 run function tsumiki:mon/ogre_angry
