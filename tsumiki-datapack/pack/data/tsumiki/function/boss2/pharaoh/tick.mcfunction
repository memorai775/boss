scoreboard players add @s tk.t 1
scoreboard players add @s tk.t2 1
particle minecraft:falling_dust{block_state:{id:"minecraft:sand"}} ~ ~3 ~ 1.2 1.2 1.2 0 8 force @a[distance=..48]
particle minecraft:wax_on ~ ~3 ~ 0.6 0.6 0.6 0 2 force @a[distance=..48]
execute if score @s tk.t matches 10.. run function tsumiki:boss2/pharaoh/sandstorm
execute if score @s tk.t2 matches 26.. run function tsumiki:boss2/pharaoh/call
execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health
execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..150 run function tsumiki:boss2/pharaoh/angry
