execute unless entity @e[type=minecraft:villager,tag=tk.n.map,distance=..8] run return run tellraw @s {"text":"お店の 人の 近くで えらんでね。","color":"gray"}
$scoreboard players set #p tk.tmp $(n)
execute unless function tsumiki:shop/pay run return run tellraw @s {"text":"エメラルドが たりない……。","color":"red"}
$execute unless function tsumiki:map/give/$(k) run give @s minecraft:emerald $(n)
