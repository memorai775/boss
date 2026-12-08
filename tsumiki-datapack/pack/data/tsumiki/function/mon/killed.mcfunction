advancement revoke @s only tsumiki:mon_kill
scoreboard players add @s tk.gain 25
execute store result score #r tk.tmp run random value 1..3
execute if score #r tk.tmp matches 1 run give @s minecraft:emerald 1
