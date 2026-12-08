summon minecraft:iron_golem ^ ^ ^2 {PlayerCreated:1b,Tags:["tk.pet","tk.bigpet"],CustomNameVisible:1b,CustomName:{text:"なかまの ゴーレム",color:"white"},attributes:[{id:"minecraft:max_health",base:120d},{id:"minecraft:scale",base:1.3d}],Health:120f}
particle minecraft:block{block_state:{id:"minecraft:iron_block"}} ^ ^1 ^2 1 1.5 1 0 120 force
particle minecraft:explosion ^ ^1 ^2 0.5 0.5 0.5 0 3 force
playsound minecraft:entity.iron_golem.repair player @a ~ ~ ~ 1 0.6
playsound minecraft:block.anvil.land player @a ~ ~ ~ 0.6 0.6
