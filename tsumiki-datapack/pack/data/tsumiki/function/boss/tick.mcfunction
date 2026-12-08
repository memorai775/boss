scoreboard players add @s tk.t 1
execute if score @s tk.t matches 100 run function tsumiki:boss/warn
execute if score @s tk.t matches 100..129 run particle minecraft:dust{color:[1.0,0.1,0.1],scale:2.0} ~ ~0.2 ~ 2.6 0 2.6 0 30 force @a[distance=..48]
execute if score @s tk.t matches 130.. run function tsumiki:boss/slam
