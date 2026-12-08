execute unless predicate tsumiki:indoors run return 0
execute store result score #d tk.tmp run function tsumiki:room/door
execute if score #d tk.tmp matches 0 run return 0
execute store result score #l tk.tmp run function tsumiki:room/light
execute if score #l tk.tmp matches 1.. run function tsumiki:quest/ready
