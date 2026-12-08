scoreboard players set @s tk.t 0
particle minecraft:explosion_emitter ~ ~ ~ 1 0 1 0 2 force
particle minecraft:block{block_state:{id:"minecraft:cobblestone"}} ~ ~0.3 ~ 3 0.2 3 0 150 force
playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1 0.5
execute as @a[distance=..6,gamemode=!spectator,gamemode=!creative] run damage @s 9 minecraft:mob_attack by @e[tag=tk.ogre,limit=1,sort=nearest]
effect give @a[distance=..6,gamemode=!spectator,gamemode=!creative] minecraft:levitation 1 3 true
