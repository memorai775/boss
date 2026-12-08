advancement revoke @s only tsumiki:talk_npc
tag @s add tk.me
execute as @e[type=minecraft:interaction,tag=tk.ntalk,distance=..8] if function tsumiki:npc/is_me run tag @s add tk.hit
playsound minecraft:entity.villager.ambient neutral @s ~ ~ ~ 1 1
execute if entity @e[type=minecraft:interaction,tag=tk.hit,tag=tk.n.inn] run function tsumiki:npc/say/inn
execute if entity @e[type=minecraft:interaction,tag=tk.hit,tag=tk.n.map] run function tsumiki:npc/say/map
execute if entity @e[type=minecraft:interaction,tag=tk.hit,tag=tk.n.priest] run function tsumiki:npc/say/priest
execute if entity @e[type=minecraft:interaction,tag=tk.hit,tag=tk.n.girl] run function tsumiki:npc/say/girl
execute if entity @e[type=minecraft:interaction,tag=tk.hit,tag=tk.n.bard] run function tsumiki:npc/say/bard
execute if entity @e[type=minecraft:interaction,tag=tk.hit,tag=tk.n.sage] run function tsumiki:npc/say/sage
execute as @e[type=minecraft:interaction,tag=tk.hit] run data remove entity @s interaction
tag @e[type=minecraft:interaction,tag=tk.hit] remove tk.hit
tag @s remove tk.me
