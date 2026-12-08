effect give @s minecraft:slowness 2 4 true
tellraw @a[distance=..32] {"text":"ゴーレムが こぶしを ふりあげた！ ジャンプで かわせ！","color":"red"}
playsound minecraft:entity.iron_golem.attack hostile @a[distance=..32] ~ ~ ~ 1 0.5
