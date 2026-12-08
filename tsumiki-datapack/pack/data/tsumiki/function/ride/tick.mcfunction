execute store result score #rr tk.tmp run function tsumiki:ride/has_rider
execute if score #rr tk.tmp matches 1 run scoreboard players set @s tk.t 0
execute if score #rr tk.tmp matches 0 run scoreboard players add @s tk.t 1
execute if score #rr tk.tmp matches 1 if entity @s[tag=tk.m.horse] run function tsumiki:ride/trail/horse
execute if score #rr tk.tmp matches 1 if entity @s[tag=tk.m.camel] run function tsumiki:ride/trail/camel
execute if score #rr tk.tmp matches 1 if entity @s[tag=tk.m.bonehorse] run function tsumiki:ride/trail/bonehorse
execute if score #rr tk.tmp matches 1 if entity @s[tag=tk.m.nautilus] run function tsumiki:ride/trail/nautilus
execute if score #rr tk.tmp matches 1 if entity @s[tag=tk.m.whale] run function tsumiki:ride/trail/whale
execute if score @s tk.t matches 240.. run function tsumiki:ride/poof
