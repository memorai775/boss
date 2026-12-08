advancement revoke @s only tsumiki:ice_kill
scoreboard players add @s tk.gain 350
give @s minecraft:emerald 12
execute at @s run particle minecraft:totem_of_undying ~ ~2 ~ 2 2 2 0.6 200 force
execute at @s run particle minecraft:firework ~ ~3 ~ 2 2 2 0.2 100 force
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は こおりの女王 セリシアを たおした！","color":"gold","bold":true}]
execute at @s run scoreboard players set @a[distance=..48] tk.ice 1
scoreboard players set @s tk.ice 1
give @s minecraft:diamond_boots[custom_name={text:"こおりのブーツ",color:"aqua",italic:false},enchantments={"minecraft:frost_walker":2,"minecraft:feather_falling":4}] 1
execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
