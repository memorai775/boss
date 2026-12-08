scoreboard players operation #t tk.tmp = @s tk.kills
scoreboard players operation #t tk.tmp -= @s tk.base
execute if score #t tk.tmp matches 10.. run function tsumiki:quest/ready
