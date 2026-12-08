execute unless entity @e[type=minecraft:villager,tag=tk.n.priest,distance=..8] run return run tellraw @s {"text":"お店の 人の 近くで えらんでね。","color":"gray"}
effect clear @s minecraft:poison
effect clear @s minecraft:wither
effect clear @s minecraft:slowness
effect clear @s minecraft:weakness
effect clear @s minecraft:hunger
effect clear @s minecraft:mining_fatigue
effect clear @s minecraft:blindness
effect clear @s minecraft:darkness
effect clear @s minecraft:nausea
particle minecraft:end_rod ~ ~1 ~ 0.4 0.8 0.4 0.05 40
playsound minecraft:block.beacon.activate player @s ~ ~ ~ 1 1.5
tellraw @s [{"text":"【神父 ロウ】","color":"aqua"},{"text":"わるいものは はらわれました。ゆきなさい。","color":"white"}]
