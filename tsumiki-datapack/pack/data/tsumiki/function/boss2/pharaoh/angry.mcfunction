tag @s add tk.angry
effect give @s minecraft:speed infinite 0 true
particle minecraft:angry_villager ~ ~3 ~ 1 1 1 0 20 force
tellraw @a[distance=..40] {"text":"ファラオの のろいが 王の間を つつむ！","color":"gold","bold":true}
effect give @a[distance=..24] minecraft:weakness 20 0
effect give @a[distance=..24] minecraft:hunger 20 1
effect give @s minecraft:resistance infinite 0 true
execute positioned ~2 ~1 ~-1 run function tsumiki:mon/s/mummy
execute positioned ~-2 ~1 ~0 run function tsumiki:mon/s/mummy
execute positioned ~2 ~1 ~1 run function tsumiki:mon/s/mummy
