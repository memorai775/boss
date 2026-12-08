summon minecraft:stray ~ ~ ~ {Tags:["tk.b.ice","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"こおりの女王 セリシア",color:"aqua",bold:true},Health:280f,attributes:[{id:"minecraft:max_health",base:280d},{id:"minecraft:scale",base:2.4d},{id:"minecraft:knockback_resistance",base:1d},{id:"minecraft:follow_range",base:40d},{id:"minecraft:armor",base:8d}],equipment:{mainhand:{id:"minecraft:bow",count:1},head:{id:"minecraft:diamond_helmet",count:1}},drop_chances:{mainhand:0.0f,head:0.0f},active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}
particle minecraft:explosion_emitter ~ ~1 ~ 1 1 1 0 3 force
particle minecraft:end_rod ~ ~2 ~ 2 2 2 0.2 100 force
playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 1 1.1
title @a[distance=..40] times 10 60 20
title @a[distance=..40] subtitle {"text":"こおりの女王 セリシアが あらわれた！","color":"aqua"}
title @a[distance=..40] title {"text":"ボスせんとう","color":"aqua","bold":true}
