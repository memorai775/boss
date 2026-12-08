advancement revoke @s only tsumiki:ogre_kill
scoreboard players add @s tk.gain 200
give @s minecraft:emerald 8
execute at @s run particle minecraft:totem_of_undying ~ ~1 ~ 1 1 1 0.5 150 force
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は まものの巣の主 オーガを たおした！","color":"gold","bold":true}]
execute at @s run scoreboard players set @a[distance=..48] tk.ogre 1
scoreboard players set @s tk.ogre 1
execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
