summon minecraft:wither_skeleton ~ ~ ~ {Tags:["tk.zerg","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"古代王 ゼルグ",color:"dark_aqua",bold:true},Health:320f,attributes:[{id:"minecraft:max_health",base:320d},{id:"minecraft:scale",base:2.4d},{id:"minecraft:attack_damage",base:10d},{id:"minecraft:knockback_resistance",base:1d},{id:"minecraft:follow_range",base:48d},{id:"minecraft:armor",base:10d},{id:"minecraft:movement_speed",base:0.28d}],equipment:{mainhand:{id:"minecraft:netherite_sword",count:1},head:{id:"minecraft:golden_helmet",count:1}},drop_chances:{mainhand:0.0f,head:0.0f},active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}
summon minecraft:lightning_bolt ~ ~ ~
particle minecraft:sculk_soul ~ ~2 ~ 2 2 2 0.1 200 force
particle minecraft:soul_fire_flame ~ ~1 ~ 3 1 3 0.05 200 force
playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 1 0.8
title @a[distance=..40] times 10 60 20
title @a[distance=..40] subtitle {"text":"古代王 ゼルグが ねむりから さめた！","color":"aqua"}
title @a[distance=..40] title {"text":"ボスせんとう","color":"dark_aqua","bold":true}
