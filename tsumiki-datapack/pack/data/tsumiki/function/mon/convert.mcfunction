execute if entity @s[type=minecraft:zombie] if score #r tk.tmp matches 8..13 run return run function tsumiki:mon/swap {k:"goblin"}
execute if entity @s[type=minecraft:zombie] if score #r tk.tmp matches 14..17 run return run function tsumiki:mon/swap {k:"ghost"}
execute if entity @s[type=minecraft:skeleton] if score #r tk.tmp matches 8..15 run return run function tsumiki:mon/swap {k:"knight"}
execute if entity @s[type=minecraft:creeper] if score #r tk.tmp matches 8..12 run return run function tsumiki:mon/swap {k:"thunder"}
