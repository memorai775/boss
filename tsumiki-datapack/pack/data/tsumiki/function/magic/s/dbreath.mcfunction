function tsumiki:magic/power {base:6}
playsound minecraft:entity.ender_dragon.shoot player @a ~ ~ ~ 1 1.3
playsound minecraft:item.firecharge.use player @a ~ ~ ~ 1 0.8
execute positioned ^ ^ ^1 run function tsumiki:magic/fx/cone/1
tag @e[type=#tsumiki:enemies] remove tk.hit
