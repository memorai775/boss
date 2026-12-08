advancement revoke @s only tsumiki:dig_treasure
scoreboard players set @s tk.dig 1
scoreboard players add @s tk.gain 60
title @s times 5 50 20
title @s title {"text":"お宝 はっけん！","color":"gold","bold":true}
particle minecraft:totem_of_undying ~ ~1 ~ 0.6 0.6 0.6 0.4 80
particle minecraft:wax_on ~ ~1 ~ 1 1 1 0 40
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1.3
