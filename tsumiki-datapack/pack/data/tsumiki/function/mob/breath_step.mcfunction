scoreboard players add #bs tk.tmp 1
$particle $(p) ~ ~ ~ 0.25 0.25 0.25 0.03 10 force @a[distance=..64]
$particle $(q) ~ ~ ~ 0.2 0.2 0.2 0 2 force @a[distance=..64]
$execute as @a[distance=..1.7,tag=!tk.burned,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/hit/$(kind)
execute if score #bs tk.tmp >= #bmax tk.tmp run return 0
execute unless block ~ ~ ~ #tsumiki:passable run return run particle minecraft:explosion ~ ~ ~ 0 0 0 0 1 force
$execute positioned ^ ^ ^0.8 run function tsumiki:mob/breath_step {p:"$(p)",q:"$(q)",kind:"$(kind)"}
