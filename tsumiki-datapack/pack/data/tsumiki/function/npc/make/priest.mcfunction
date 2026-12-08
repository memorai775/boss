summon minecraft:villager ~ ~ ~ {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"神父 ロウ",color:"aqua",bold:true},Tags:["tk.townnpc","tk.n.priest"],VillagerData:{profession:"minecraft:cleric",type:"minecraft:snow",level:5},VillagerDataFinalized:1b,Xp:250}
summon minecraft:interaction ~ ~ ~ {width:1.0f,height:2.2f,response:1b,Tags:["tk.townnpc","tk.ntalk","tk.n.priest"]}
execute as @e[type=minecraft:villager,tag=tk.townnpc,distance=..0.5] at @s run tp @s ~ ~ ~ facing entity @p
particle minecraft:happy_villager ~ ~1 ~ 0.4 0.8 0.4 0 10
