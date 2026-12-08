summon minecraft:phantom ~ ~ ~ {CustomName:{text:"空の覇者 ヴァルガ",color:"dark_red",bold:true},CustomNameVisible:1b,PersistenceRequired:1b,Tags:["tk.dragon","tk.seen"],Health:360f,attributes:[{id:"minecraft:max_health",base:360d},{id:"minecraft:scale",base:8d},{id:"minecraft:attack_damage",base:12d},{id:"minecraft:follow_range",base:96d},{id:"minecraft:armor",base:6d}],active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}
particle minecraft:explosion_emitter ~ ~ ~ 3 2 3 0 8 force
particle minecraft:flame ~ ~ ~ 4 3 4 0.2 400 force
playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..128] ~ ~ ~ 3 0.7
title @a[distance=..128] times 10 60 20
title @a[distance=..128] subtitle {"text":"空の覇者 ヴァルガが あらわれた！","color":"red"}
title @a[distance=..128] title {"text":"ボスせんとう","color":"dark_red","bold":true}
