scoreboard players set #b tk.tmp 1
bossbar set tsumiki:dboss visible true
bossbar set tsumiki:dboss name {"selector":"@s"}
execute at @s run bossbar set tsumiki:dboss players @a[distance=..40]
execute store result bossbar tsumiki:dboss max run attribute @s minecraft:max_health base get
execute store result bossbar tsumiki:dboss value run data get entity @s Health
