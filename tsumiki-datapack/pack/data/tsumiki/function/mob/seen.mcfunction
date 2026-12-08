tag @s add tk.seen
execute if entity @s[type=minecraft:slime] if data entity @s {Size:0} if predicate tsumiki:chance_gold run return run function tsumiki:mob/gold
execute store result score #r tk.tmp run random value 1..100
execute unless score #r tk.tmp matches ..7 run return run function tsumiki:mon/convert
execute if entity @s[type=minecraft:zombie] run return run function tsumiki:mob/elite/fire
execute if entity @s[type=minecraft:husk] run return run function tsumiki:mob/elite/fire
execute if entity @s[type=minecraft:drowned] run return run function tsumiki:mob/elite/fire
execute if entity @s[type=minecraft:zombie_villager] run return run function tsumiki:mob/elite/fire
execute if entity @s[type=minecraft:skeleton] run return run function tsumiki:mob/elite/ice
execute if entity @s[type=minecraft:stray] run return run function tsumiki:mob/elite/ice
execute if entity @s[type=minecraft:bogged] run return run function tsumiki:mob/elite/ice
execute if entity @s[type=minecraft:spider] run return run function tsumiki:mob/elite/poison
execute if entity @s[type=minecraft:cave_spider] run return run function tsumiki:mob/elite/poison
