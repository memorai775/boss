tag @s add tk.angry
effect give @s minecraft:speed infinite 0 true
particle minecraft:angry_villager ~ ~3 ~ 1 1 1 0 20 force
tellraw @a[distance=..40] {"text":"テンペストが 雷雲を よんだ！ 青い輪から はなれろ！","color":"white","bold":true}
summon minecraft:lightning_bolt ~ ~ ~
