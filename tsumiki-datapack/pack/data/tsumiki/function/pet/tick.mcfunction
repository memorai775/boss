scoreboard players add @s tk.t 1
execute if entity @s[tag=!tk.bigpet] if score @s tk.t matches 90.. run function tsumiki:pet/poof
execute if entity @s[tag=tk.bigpet] if score @s tk.t matches 120.. run function tsumiki:pet/poof
