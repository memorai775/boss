schedule function tsumiki:loop 10t replace
execute as @a[tag=!tk.init] at @s run function tsumiki:player/init
function tsumiki:exp/kills
execute as @a[scores={tk.gain=1..}] at @s run function tsumiki:exp/gain
execute as @e[type=minecraft:player,scores={tk.death=1..}] run function tsumiki:player/respawn
scoreboard players enable @a tk.status
scoreboard players enable @a tk.help
execute as @a[scores={tk.status=1..}] run function tsumiki:player/status
execute as @a[scores={tk.help=1..}] run function tsumiki:player/help
execute as @a[scores={tk.intro=1,tk.ready=0}] at @s run function tsumiki:quest/check
execute at @e[type=minecraft:villager,tag=tk.npc] if entity @a[distance=..48,scores={tk.ready=1}] run particle minecraft:happy_villager ~ ~2.4 ~ 0.25 0.2 0.25 0 4
execute at @e[type=minecraft:villager,tag=tk.npc] if entity @a[distance=..48,scores={tk.intro=0}] run particle minecraft:happy_villager ~ ~2.4 ~ 0.25 0.2 0.25 0 4
function tsumiki:boss/bar
scoreboard players enable @a tk.jobsel
scoreboard players enable @a tk.menu
execute as @a[scores={tk.jobsel=1..}] at @s run function tsumiki:job/select
execute as @a[scores={tk.menu=1..}] run function tsumiki:job/menu
scoreboard players add @a[scores={tk.job=1..}] tk.mp 1
scoreboard players add @a[scores={tk.job=2..3}] tk.mp 1
execute as @a[scores={tk.job=1..}] if score @s tk.mp > @s tk.mpmax run scoreboard players operation @s tk.mp = @s tk.mpmax
execute as @a if items entity @s weapon.mainhand *[custom_data~{tk_spell:1b}] run function tsumiki:magic/mpbar
execute as @e[type=#tsumiki:enemies,tag=!tk.seen] run function tsumiki:mob/seen
execute as @e[tag=tk.e.fire] at @s run function tsumiki:mob/aura/fire
execute as @e[tag=tk.e.ice] at @s run function tsumiki:mob/aura/ice
execute as @e[tag=tk.e.poison] at @s run function tsumiki:mob/aura/poison
execute as @e[type=minecraft:phantom,tag=tk.wyvern] at @s run function tsumiki:mob/wyvern
execute as @e[type=minecraft:phantom,tag=tk.dragon] at @s run function tsumiki:dragon/tick
function tsumiki:dragon/bar
scoreboard players add #wy tk.t 1
execute if score #wy tk.t matches 120.. run function tsumiki:mob/wyvern_check
scoreboard players enable @a tk.shop
execute as @a[scores={tk.shop=1..}] at @s run function tsumiki:shop/use
execute as @e[type=minecraft:marker,tag=tk.spot] at @s if entity @a[distance=..48] run function tsumiki:spot/go
execute as @e[tag=tk.mon] at @s run function tsumiki:mon/aura
execute as @e[type=minecraft:piglin_brute,tag=tk.ogre] at @s run function tsumiki:mon/ogre_tick
execute as @e[type=minecraft:wither_skeleton,tag=tk.zerg] at @s run function tsumiki:mon/zerg_tick
function tsumiki:mon/dbar
execute as @e[tag=tk.b.ice] at @s run function tsumiki:boss2/ice/tick
execute as @e[tag=tk.b.pharaoh] at @s run function tsumiki:boss2/pharaoh/tick
execute as @e[tag=tk.b.wind] at @s run function tsumiki:boss2/wind/tick
execute as @e[tag=tk.pet] at @s run function tsumiki:pet/tick
execute as @e[tag=tk.mount] at @s run function tsumiki:ride/tick
