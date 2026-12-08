scoreboard players set @s tk.t2 0
tellraw @a[distance=..64] {"text":"ヴァルガが 炎の雨を ふらせる！ 赤い輪から はなれろ！","color":"red"}
execute at @a[distance=..64,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["tk.rain"]}
playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..64] ~ ~ ~ 1.5 1.1
