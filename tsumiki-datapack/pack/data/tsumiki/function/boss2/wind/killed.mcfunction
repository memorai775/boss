advancement revoke @s only tsumiki:wind_kill
scoreboard players add @s tk.gain 450
give @s minecraft:emerald 16
execute at @s run particle minecraft:totem_of_undying ~ ~2 ~ 2 2 2 0.6 200 force
execute at @s run particle minecraft:firework ~ ~3 ~ 2 2 2 0.2 100 force
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は かぜの王 テンペストを たおした！","color":"gold","bold":true}]
execute at @s run scoreboard players set @a[distance=..48] tk.wind 1
scoreboard players set @s tk.wind 1
function tsumiki:ride/give/whale
give @s minecraft:trident[custom_name={text:"あらしのやり",color:"white",italic:false},enchantments={"minecraft:channeling":1,"minecraft:loyalty":3,"minecraft:impaling":3}] 1
execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
