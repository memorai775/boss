execute unless entity @e[type=#tsumiki:enemies,distance=..1.6] run return run title @a[tag=tk.caster] actionbar {"text":"ぬすめる 相手が いない","color":"gray"}
execute as @e[type=#tsumiki:enemies,distance=..1.6,limit=1,sort=nearest] at @s run function tsumiki:magic/fx/steal_one
