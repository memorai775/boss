summon minecraft:piglin_brute ~ ~ ~ {Tags:["tk.ogre","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"まものの巣の主 オーガ",color:"dark_red",bold:true},IsImmuneToZombification:1b,Health:220f,attributes:[{id:"minecraft:max_health",base:220d},{id:"minecraft:scale",base:2.0d},{id:"minecraft:attack_damage",base:9d},{id:"minecraft:knockback_resistance",base:1d},{id:"minecraft:follow_range",base:40d},{id:"minecraft:armor",base:6d}],equipment:{mainhand:{id:"minecraft:golden_axe",count:1}},drop_chances:{mainhand:0.0f}}
particle minecraft:large_smoke ~ ~2 ~ 2 2 2 0.05 200 force
particle minecraft:flame ~ ~1 ~ 2 1 2 0.1 100 force
playsound minecraft:entity.ravager.roar hostile @a[distance=..48] ~ ~ ~ 2 0.6
title @a[distance=..32] times 10 50 20
title @a[distance=..32] subtitle {"text":"まものの巣の主 オーガが あらわれた！","color":"red"}
title @a[distance=..32] title {"text":"ボスせんとう","color":"dark_red","bold":true}
