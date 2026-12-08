advancement revoke @s only tsumiki:golem_kill
tellraw @a [{"selector":"@s","color":"yellow"},{"text":" は しじまのゴーレムを たおした！","color":"gold","bold":true}]
give @s minecraft:heart_of_the_sea[custom_name={text:"ゴーレムの核",color:"light_purple",italic:false}] 1
execute as @a[scores={tk.q=7,tk.ready=0}] at @s run function tsumiki:quest/ready
execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
