execute store result score #t tk.tmp at @e[type=minecraft:villager,tag=tk.npc,limit=1] if entity @e[type=minecraft:villager,tag=!tk.npc,distance=..32]
execute if score #t tk.tmp matches 3.. run function tsumiki:quest/ready
