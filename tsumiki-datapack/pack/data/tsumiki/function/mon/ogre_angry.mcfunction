tag @s add tk.angry
effect give @s minecraft:speed infinite 0 true
effect give @s minecraft:strength infinite 0 true
execute positioned ~3 ~ ~ run function tsumiki:mon/s/goblin
execute positioned ~-3 ~ ~ run function tsumiki:mon/s/goblin
execute positioned ~ ~ ~3 run function tsumiki:mon/s/goblin
tellraw @a[distance=..32] {"text":"オーガが ほえ、ゴブリンの 手下を よびよせた！","color":"dark_red","bold":true}
playsound minecraft:entity.ravager.roar hostile @a[distance=..48] ~ ~ ~ 2 0.8
