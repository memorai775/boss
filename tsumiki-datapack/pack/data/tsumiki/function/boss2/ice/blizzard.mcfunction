tellraw @a[distance=..32] {"text":"ふぶきが ふきあれる！","color":"aqua"}
playsound minecraft:entity.breeze.wind_burst hostile @a[distance=..40] ~ ~ ~ 1 0.5
execute at @a[distance=..20,gamemode=!creative,gamemode=!spectator] run particle minecraft:snowflake ~ ~1.5 ~ 2 1.5 2 0.2 150 force
execute as @a[distance=..20,gamemode=!creative,gamemode=!spectator] run damage @s 3 minecraft:freeze by @e[tag=tk.b.ice,limit=1]
effect give @a[distance=..20,gamemode=!creative,gamemode=!spectator] minecraft:slowness 4 2
execute if entity @s[tag=tk.angry] at @a[distance=..24,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["tk.icicle"]}
