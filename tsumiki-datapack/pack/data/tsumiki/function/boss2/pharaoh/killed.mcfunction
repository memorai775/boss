advancement revoke @s only tsumiki:pharaoh_kill
scoreboard players add @s tk.gain 400
give @s minecraft:emerald 14
execute at @s run particle minecraft:totem_of_undying ~ ~2 ~ 2 2 2 0.6 200 force
execute at @s run particle minecraft:firework ~ ~3 ~ 2 2 2 0.2 100 force
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は ファラオ アンクを たおした！","color":"gold","bold":true}]
execute at @s run scoreboard players set @a[distance=..48] tk.phar 1
scoreboard players set @s tk.phar 1
give @s minecraft:totem_of_undying 1
give @s minecraft:gold_block 4
execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
