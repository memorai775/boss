advancement revoke @s only tsumiki:drink_mp
scoreboard players add @s tk.mp 30
execute if score @s tk.mp > @s tk.mpmax run scoreboard players operation @s tk.mp = @s tk.mpmax
particle minecraft:glow ~ ~1 ~ 0.4 0.6 0.4 0 20
playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1.4
tellraw @s {"text":"MPが 30 回復した！","color":"aqua"}
