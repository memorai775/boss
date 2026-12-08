function tsumiki:magic/power {base:10}
summon minecraft:wolf ^2.50 ^ ^1.00 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"けものの むれ",color:"gold"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
summon minecraft:wolf ^1.25 ^ ^3.17 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"けものの むれ",color:"gold"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
summon minecraft:wolf ^-1.25 ^ ^3.17 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"けものの むれ",color:"gold"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
summon minecraft:wolf ^-2.50 ^ ^1.00 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"けものの むれ",color:"gold"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
summon minecraft:wolf ^-1.25 ^ ^-1.17 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"けものの むれ",color:"gold"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
summon minecraft:wolf ^1.25 ^ ^-1.17 {Tags:["tk.pet","tk.newpet"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"けものの むれ",color:"gold"},attributes:[{id:"minecraft:max_health",base:30d},{id:"minecraft:attack_damage",base:6d},{id:"minecraft:movement_speed",base:0.4d}],Health:30f}
execute as @e[tag=tk.newpet] run data modify entity @s Owner set from entity @a[tag=tk.caster,limit=1] UUID
execute at @e[tag=tk.newpet] run particle minecraft:poof ~ ~0.6 ~ 0.4 0.4 0.4 0.05 20 force
tag @e[tag=tk.newpet] remove tk.newpet
execute as @e[type=#tsumiki:enemies,distance=..8] at @s run function tsumiki:magic/fx/stampede_hit
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~4.00 ~0.3 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~3.90 ~0.3 ~0.89 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~3.60 ~0.3 ~1.74 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~3.13 ~0.3 ~2.49 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~2.49 ~0.3 ~3.13 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~1.74 ~0.3 ~3.60 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~0.89 ~0.3 ~3.90 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~0.00 ~0.3 ~4.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-0.89 ~0.3 ~3.90 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-1.74 ~0.3 ~3.60 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-2.49 ~0.3 ~3.13 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-3.13 ~0.3 ~2.49 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-3.60 ~0.3 ~1.74 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-3.90 ~0.3 ~0.89 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-4.00 ~0.3 ~0.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-3.90 ~0.3 ~-0.89 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-3.60 ~0.3 ~-1.74 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-3.13 ~0.3 ~-2.49 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-2.49 ~0.3 ~-3.13 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-1.74 ~0.3 ~-3.60 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-0.89 ~0.3 ~-3.90 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~-0.00 ~0.3 ~-4.00 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~0.89 ~0.3 ~-3.90 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~1.74 ~0.3 ~-3.60 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~2.49 ~0.3 ~-3.13 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~3.13 ~0.3 ~-2.49 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~3.60 ~0.3 ~-1.74 0 0 0 0 1 force
particle minecraft:dust{color:[0.9,0.7,0.2],scale:2.0} ~3.90 ~0.3 ~-0.89 0 0 0 0 1 force
particle minecraft:block{block_state:{id:"minecraft:dirt"}} ~ ~0.3 ~ 4 0.2 4 0 200 force
playsound minecraft:entity.wolf_big.growl player @a ~ ~ ~ 1 0.8
playsound minecraft:entity.ravager.roar player @a ~ ~ ~ 0.6 1.4
