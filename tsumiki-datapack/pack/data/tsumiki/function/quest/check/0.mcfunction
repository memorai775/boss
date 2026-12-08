execute store result score @s tk.tmp if items entity @s container.* #minecraft:logs
execute if score @s tk.tmp matches 16.. run function tsumiki:quest/ready
