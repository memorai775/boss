execute if entity @e[type=minecraft:phantom,tag=tk.wyvern,distance=..96] run return 0
execute store result score #r tk.tmp run random value 1..100
execute unless score #r tk.tmp matches ..35 run return 0
execute store result score #d tk.tmp run random value 1..4
execute if score #d tk.tmp matches 1 positioned ~28 ~22 ~ run function tsumiki:mob/wyvern_spawn
execute if score #d tk.tmp matches 2 positioned ~-28 ~22 ~ run function tsumiki:mob/wyvern_spawn
execute if score #d tk.tmp matches 3 positioned ~ ~22 ~28 run function tsumiki:mob/wyvern_spawn
execute if score #d tk.tmp matches 4 positioned ~ ~22 ~-28 run function tsumiki:mob/wyvern_spawn
