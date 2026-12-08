tag @s add tk.angry
execute positioned ~6 ~ ~ run summon minecraft:phantom ~ ~ ~ {CustomName:{text:"ひりゅう",color:"red",bold:true},CustomNameVisible:1b,Tags:["tk.wyvern","tk.elite","tk.seen"],Health:60f,attributes:[{id:"minecraft:max_health",base:60d},{id:"minecraft:scale",base:3.5d},{id:"minecraft:attack_damage",base:7d},{id:"minecraft:follow_range",base:64d}],active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}
execute positioned ~-6 ~ ~ run summon minecraft:phantom ~ ~ ~ {CustomName:{text:"ひりゅう",color:"red",bold:true},CustomNameVisible:1b,Tags:["tk.wyvern","tk.elite","tk.seen"],Health:60f,attributes:[{id:"minecraft:max_health",base:60d},{id:"minecraft:scale",base:3.5d},{id:"minecraft:attack_damage",base:7d},{id:"minecraft:follow_range",base:64d}],active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}
effect give @s minecraft:speed infinite 1 true
tellraw @a[distance=..96] {"text":"ヴァルガが 怒りの さけびを あげ、ひりゅうを よびよせた！","color":"dark_red","bold":true}
playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..96] ~ ~ ~ 3 0.5
