scoreboard players operation #t tk.tmp = @s tk.sleep
scoreboard players operation #t tk.tmp -= @s tk.base
execute if score #t tk.tmp matches 1.. run function tsumiki:quest/ready
