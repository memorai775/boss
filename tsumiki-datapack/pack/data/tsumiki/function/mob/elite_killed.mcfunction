advancement revoke @s only tsumiki:elite_kill
scoreboard players add @s tk.gain 50
give @s minecraft:emerald 2
tellraw @s {"text":"強敵を たおした！ けいけんち +50 と エメラルドを 手に入れた！","color":"gold"}
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.5 1.6
