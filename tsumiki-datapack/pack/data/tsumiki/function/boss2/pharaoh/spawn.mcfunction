summon minecraft:husk ~ ~ ~ {Tags:["tk.b.pharaoh","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"ファラオ アンク",color:"gold",bold:true},Health:300f,attributes:[{id:"minecraft:max_health",base:300d},{id:"minecraft:scale",base:2.3d},{id:"minecraft:knockback_resistance",base:1d},{id:"minecraft:follow_range",base:40d},{id:"minecraft:armor",base:8d},{id:"minecraft:attack_damage",base:9d},{id:"minecraft:spawn_reinforcements",base:0d}],IsBaby:0b,CanPickUpLoot:0b,equipment:{mainhand:{id:"minecraft:golden_spear",count:1},head:{id:"minecraft:golden_helmet",count:1},chest:{id:"minecraft:golden_chestplate",count:1}},drop_chances:{mainhand:0.0f,head:0.0f,chest:0.0f}}
particle minecraft:explosion_emitter ~ ~1 ~ 1 1 1 0 3 force
particle minecraft:end_rod ~ ~2 ~ 2 2 2 0.2 100 force
playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 1 1.1
title @a[distance=..40] times 10 60 20
title @a[distance=..40] subtitle {"text":"ファラオ アンクが あらわれた！","color":"gold"}
title @a[distance=..40] title {"text":"ボスせんとう","color":"gold","bold":true}
