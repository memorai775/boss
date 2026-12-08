scoreboard players set @s tk.t 0
tellraw @a[distance=..32] {"text":"たつまきが まきあがる！","color":"white"}
playsound minecraft:entity.breeze.wind_burst hostile @a[distance=..48] ~ ~ ~ 2 0.6
execute at @a[distance=..12,gamemode=!creative,gamemode=!spectator] run particle minecraft:gust ~ ~1 ~ 1 1 1 0 6 force
execute at @a[distance=..12,gamemode=!creative,gamemode=!spectator] run particle minecraft:cloud ~ ~ ~ 0.6 2 0.6 0.1 60 force
execute as @a[distance=..12,gamemode=!creative,gamemode=!spectator] run damage @s 4 minecraft:mob_attack by @e[tag=tk.b.wind,limit=1]
effect give @a[distance=..12,gamemode=!creative,gamemode=!spectator] minecraft:levitation 1 6
