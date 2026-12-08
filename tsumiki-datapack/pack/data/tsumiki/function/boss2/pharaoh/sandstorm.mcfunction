scoreboard players set @s tk.t 0
tellraw @a[distance=..32] {"text":"すなあらしが まきおこる！","color":"yellow"}
playsound minecraft:entity.husk.converted_to_zombie hostile @a[distance=..40] ~ ~ ~ 1 0.5
playsound minecraft:weather.rain hostile @a[distance=..40] ~ ~ ~ 1 0.6
execute at @a[distance=..16,gamemode=!creative,gamemode=!spectator] run particle minecraft:falling_dust{block_state:{id:"minecraft:sand"}} ~ ~1.5 ~ 2 1.5 2 0 200 force
execute at @a[distance=..16,gamemode=!creative,gamemode=!spectator] run particle minecraft:cloud ~ ~1 ~ 2 1 2 0.2 40 force
execute as @a[distance=..16,gamemode=!creative,gamemode=!spectator] run damage @s 4 minecraft:mob_attack by @e[tag=tk.b.pharaoh,limit=1]
effect give @a[distance=..16,gamemode=!creative,gamemode=!spectator] minecraft:blindness 3 0
