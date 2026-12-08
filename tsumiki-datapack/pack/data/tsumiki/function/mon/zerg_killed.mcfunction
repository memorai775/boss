advancement revoke @s only tsumiki:zerg_kill
scoreboard players add @s tk.gain 400
give @s minecraft:emerald 16
execute at @s run particle minecraft:end_rod ~ ~2 ~ 3 3 3 0.2 300 force
execute at @s run particle minecraft:totem_of_undying ~ ~2 ~ 2 2 2 0.6 200 force
kill @e[type=minecraft:vex,tag=tk.mon,distance=..48]
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は 古代王ゼルグを しずめた！ 都に 光が もどっていく……","color":"aqua","bold":true}]
execute at @s run scoreboard players set @a[distance=..48] tk.zerg 1
scoreboard players set @s tk.zerg 1
execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.8
