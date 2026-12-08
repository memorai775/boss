execute unless entity @a[distance=..4,gamemode=!spectator] run return 0
function tsumiki:mon/s/mimic
playsound minecraft:block.chest.open hostile @a[distance=..16] ~ ~ ~ 1 0.5
tellraw @a[distance=..16] {"text":"宝箱が……うごいた！？ ミミックだ！","color":"gold","bold":true}
kill @s
