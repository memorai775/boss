summon minecraft:wolf ^1.50 ^ ^1.00 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"なかまの おおかみ",color:"green"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
summon minecraft:wolf ^-1.50 ^ ^1.00 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"なかまの おおかみ",color:"green"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
execute as @e[tag=tk.newpet] run data modify entity @s Owner set from entity @a[tag=tk.caster,limit=1] UUID
execute at @e[tag=tk.newpet] run particle minecraft:poof ~ ~0.6 ~ 0.4 0.4 0.4 0.05 20 force
tag @e[tag=tk.newpet] remove tk.newpet
particle minecraft:happy_villager ~ ~1 ~ 1.5 0.5 1.5 0 30 force
playsound minecraft:entity.wolf_big.growl player @a ~ ~ ~ 1 1
