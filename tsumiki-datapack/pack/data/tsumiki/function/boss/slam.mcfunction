scoreboard players set @s tk.t 0
particle minecraft:explosion_emitter ~ ~ ~ 0 0 0 0 1 force
particle minecraft:block{block_state:{Name:"minecraft:stone"}} ~ ~0.2 ~ 2.6 0.1 2.6 0 120 force
playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1 0.6
execute as @a[distance=..5.5,gamemode=!spectator,gamemode=!creative] at @s unless block ~ ~-0.3 ~ #minecraft:air run damage @s 10 minecraft:mob_attack by @e[type=minecraft:zombie,tag=tk.golem,limit=1,sort=nearest]
execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health
execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..80 run function tsumiki:boss/angry
