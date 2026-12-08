summon minecraft:breeze ~ ~ ~ {Tags:["tk.b.wind","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"かぜの王 テンペスト",color:"white",bold:true},Health:260f,attributes:[{id:"minecraft:max_health",base:260d},{id:"minecraft:scale",base:3.0d},{id:"minecraft:knockback_resistance",base:1d},{id:"minecraft:follow_range",base:40d},{id:"minecraft:armor",base:8d}],active_effects:[{id:"minecraft:slow_falling",amplifier:0b,duration:-1,show_particles:0b}]}
particle minecraft:explosion_emitter ~ ~1 ~ 1 1 1 0 3 force
particle minecraft:end_rod ~ ~2 ~ 2 2 2 0.2 100 force
playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 1 1.1
title @a[distance=..40] times 10 60 20
title @a[distance=..40] subtitle {"text":"かぜの王 テンペストが あらわれた！","color":"white"}
title @a[distance=..40] title {"text":"ボスせんとう","color":"white","bold":true}
