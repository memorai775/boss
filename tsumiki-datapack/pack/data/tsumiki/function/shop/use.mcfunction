scoreboard players operation #s tk.tmp = @s tk.shop
scoreboard players set @s tk.shop 0
execute if score #s tk.tmp matches 1 run return run function tsumiki:shop/inn
execute if score #s tk.tmp matches 2 run return run function tsumiki:shop/map {k:"treasure",n:3}
execute if score #s tk.tmp matches 3 run return run function tsumiki:shop/map {k:"dungeon",n:5}
execute if score #s tk.tmp matches 4 run return run function tsumiki:shop/map {k:"ancient",n:10}
execute if score #s tk.tmp matches 5 run return run function tsumiki:shop/map {k:"town",n:2}
execute if score #s tk.tmp matches 6 run return run function tsumiki:shop/cure
execute if score #s tk.tmp matches 11..14 run return run function tsumiki:shop/remap
