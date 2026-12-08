summon minecraft:phantom ~ ~ ~ {CustomName:{text:"ひりゅう",color:"red",bold:true},CustomNameVisible:1b,Tags:["tk.wyvern","tk.elite","tk.seen"],Health:60f,attributes:[{id:"minecraft:max_health",base:60d},{id:"minecraft:scale",base:3.5d},{id:"minecraft:attack_damage",base:7d},{id:"minecraft:follow_range",base:64d}],active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}
particle minecraft:flame ~ ~ ~ 2 1 2 0.1 120 force
playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..96] ~ ~ ~ 2 1.3
tellraw @a[distance=..96] {"text":"夜空に 炎を まとった ひりゅうが あらわれた！","color":"red","bold":true}
