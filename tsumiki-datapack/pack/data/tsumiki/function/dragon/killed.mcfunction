advancement revoke @s only tsumiki:dragon_kill
execute at @s run particle minecraft:totem_of_undying ~ ~3 ~ 3 3 3 0.6 300 force
execute at @s run particle minecraft:firework ~ ~5 ~ 4 4 4 0.3 200 force
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は 空の覇者ヴァルガを たおした！","color":"gold","bold":true}]
execute as @a[scores={tk.q=8,tk.ready=0}] at @s run function tsumiki:quest/ready
execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.8
