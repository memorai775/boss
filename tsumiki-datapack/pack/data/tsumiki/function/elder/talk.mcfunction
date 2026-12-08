advancement revoke @s only tsumiki:talk
execute unless entity @s[tag=tk.init] run function tsumiki:player/init
playsound minecraft:entity.villager.ambient neutral @s ~ ~ ~ 1 0.8
execute if score @s tk.intro matches 0 run return run function tsumiki:elder/intro
execute if score @s tk.ready matches 1 run return run function tsumiki:quest/report
function tsumiki:elder/remind
