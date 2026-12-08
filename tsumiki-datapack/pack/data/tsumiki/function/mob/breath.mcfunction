scoreboard players set @s tk.t 0
tag @s add tk.breather
scoreboard players set #bs tk.tmp 0
$scoreboard players set #bmax tk.tmp $(n)
playsound minecraft:entity.ender_dragon.shoot hostile @a[distance=..40] ~ ~ ~ 1 1.2
$execute facing entity @p[gamemode=!creative,gamemode=!spectator] eyes positioned ^ ^ ^1 run function tsumiki:mob/breath_step {p:"$(p)",q:"$(q)",kind:"$(kind)"}
tag @s remove tk.breather
tag @a remove tk.burned
