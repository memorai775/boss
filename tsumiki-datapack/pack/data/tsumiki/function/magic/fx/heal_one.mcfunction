execute if score @a[tag=tk.caster,limit=1] tk.lv matches ..9 run effect give @s minecraft:instant_health 1 0 true
execute if score @a[tag=tk.caster,limit=1] tk.lv matches 10.. run effect give @s minecraft:instant_health 1 1 true
effect give @s minecraft:regeneration 5 0 true
particle minecraft:heart ~ ~2 ~ 0.4 0.3 0.4 0 6 force
