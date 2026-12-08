execute unless score @s tk.pid matches 1.. run function tsumiki:ride/newpid
execute if score @s tk.cd matches 1.. run return run title @s actionbar {"text":"まだ よべない……","color":"gray"}
execute if predicate tsumiki:riding run return run title @s actionbar {"text":"いまは 乗っている","color":"gray"}
scoreboard players set @s tk.cd 30
tag @s add tk.rider
execute as @e[tag=tk.mount] if score @s tk.pid = @a[tag=tk.rider,limit=1] tk.pid at @s run function tsumiki:ride/poof
$execute at @s run function tsumiki:ride/s/$(rid)
scoreboard players operation @e[tag=tk.newm] tk.pid = @s tk.pid
ride @s mount @e[tag=tk.newm,limit=1]
execute at @s run particle minecraft:poof ~ ~1 ~ 0.8 0.8 0.8 0.05 40 force
execute at @s run particle minecraft:totem_of_undying ~ ~1 ~ 0.6 0.6 0.6 0.3 30 force
playsound minecraft:item.goat_horn.sound.1 player @a ~ ~ ~ 0.6 1.4
tag @e[tag=tk.newm] remove tk.newm
tag @s remove tk.rider
