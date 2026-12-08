bossbar set tsumiki:golem visible true
bossbar set tsumiki:golem players @a[distance=..48]
execute store result bossbar tsumiki:golem value run data get entity @s Health
