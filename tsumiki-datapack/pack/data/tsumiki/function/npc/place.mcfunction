kill @e[tag=tk.elder]
summon minecraft:villager ~ ~ ~ {NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"村長ポルカ",color:"gold",bold:true},Tags:["tk.elder","tk.npc"]}
summon minecraft:interaction ~ ~ ~ {width:1.0f,height:2.2f,response:1b,Tags:["tk.elder","tk.talk"]}
execute as @e[type=minecraft:villager,tag=tk.npc,distance=..1] at @s run tp @s ~ ~ ~ facing entity @p
particle minecraft:happy_villager ~ ~1 ~ 0.4 0.8 0.4 0 20
playsound minecraft:entity.villager.celebrate neutral @a ~ ~ ~ 1 1
