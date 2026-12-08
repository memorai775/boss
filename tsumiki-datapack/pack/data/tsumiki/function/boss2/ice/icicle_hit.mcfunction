particle minecraft:snowflake ~0.00 ~12 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~12 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~11 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~11 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~10 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~10 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~9 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~9 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~8 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~8 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~7 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~7 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~6 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~6 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~5 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~5 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~4 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~4 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~3 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~3 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~2 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~2 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~1 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~1 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:snowflake ~0.00 ~0 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:end_rod ~0.00 ~0 ~0.00 0.08 0.3 0.08 0 3 force
particle minecraft:block{block_state:{id:"minecraft:packed_ice"}} ~ ~0.5 ~ 0.8 0.3 0.8 0 60 force
playsound minecraft:block.glass.break hostile @a[distance=..32] ~ ~ ~ 1 0.6
execute as @a[distance=..2.2,gamemode=!creative,gamemode=!spectator] run damage @s 8 minecraft:freeze by @e[tag=tk.b.ice,limit=1]
kill @s
