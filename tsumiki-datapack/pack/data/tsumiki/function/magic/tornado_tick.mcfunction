scoreboard players add @s tk.t 1
scoreboard players operation #ph tk.tmp = @s tk.t
scoreboard players operation #ph tk.tmp %= #8 tk.const
execute if score #ph tk.tmp matches 0 run function tsumiki:magic/fx/tornado/0
execute if score #ph tk.tmp matches 1 run function tsumiki:magic/fx/tornado/1
execute if score #ph tk.tmp matches 2 run function tsumiki:magic/fx/tornado/2
execute if score #ph tk.tmp matches 3 run function tsumiki:magic/fx/tornado/3
execute if score #ph tk.tmp matches 4 run function tsumiki:magic/fx/tornado/4
execute if score #ph tk.tmp matches 5 run function tsumiki:magic/fx/tornado/5
execute if score #ph tk.tmp matches 6 run function tsumiki:magic/fx/tornado/6
execute if score #ph tk.tmp matches 7 run function tsumiki:magic/fx/tornado/7
execute if score #ph tk.tmp matches 0 as @e[type=#tsumiki:enemies,distance=..4.5] run function tsumiki:magic/fx/tornado_hit
execute if score #ph tk.tmp matches 0 run playsound minecraft:entity.blaze.burn player @a[distance=..24] ~ ~ ~ 1 0.6
execute if score @s tk.t matches 120.. run kill @s
