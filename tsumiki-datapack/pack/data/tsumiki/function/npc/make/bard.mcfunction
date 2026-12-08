summon minecraft:villager ~ ~ ~ {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"吟遊詩人 ソラ",color:"light_purple",bold:true},Tags:["tk.townnpc","tk.n.bard"],VillagerData:{profession:"minecraft:librarian",type:"minecraft:taiga",level:5},VillagerDataFinalized:1b,Xp:250}
summon minecraft:interaction ~ ~ ~ {width:1.0f,height:2.2f,response:1b,Tags:["tk.townnpc","tk.ntalk","tk.n.bard"]}
execute as @e[type=minecraft:villager,tag=tk.townnpc,distance=..0.5] at @s run tp @s ~ ~ ~ facing entity @p
particle minecraft:happy_villager ~ ~1 ~ 0.4 0.8 0.4 0 10
