kill @e[tag=tk.elder]
kill @e[tag=tk.golem]
bossbar remove tsumiki:golem
bossbar remove tsumiki:dboss
kill @e[tag=tk.townnpc]
kill @e[tag=tk.pet]
kill @e[tag=tk.mount]
kill @e[tag=tk.tornado]
kill @e[tag=tk.icicle]
kill @e[tag=tk.mon]
kill @e[tag=tk.dboss]
kill @e[tag=tk.bolt]
bossbar remove tsumiki:dragon
kill @e[tag=tk.wyvern]
kill @e[tag=tk.dragon]
kill @e[tag=tk.rain]
execute as @a run attribute @s minecraft:armor modifier remove tsumiki:job_armor
execute as @a run attribute @s minecraft:attack_speed modifier remove tsumiki:job_aspd
execute as @a run attribute @s minecraft:attack_damage modifier remove tsumiki:job_atk
execute as @a run attribute @s minecraft:max_health modifier remove tsumiki:job_hp
execute as @a run attribute @s minecraft:knockback_resistance modifier remove tsumiki:job_kb
execute as @a run attribute @s minecraft:movement_speed modifier remove tsumiki:job_speed
schedule clear tsumiki:loop
execute as @a run attribute @s minecraft:max_health modifier remove tsumiki:level_hp
execute as @a run attribute @s minecraft:attack_damage modifier remove tsumiki:level_atk
tag @a remove tk.init
scoreboard objectives remove tk.ice
scoreboard objectives remove tk.phar
scoreboard objectives remove tk.wind
scoreboard objectives remove tk.pid
scoreboard objectives remove tk.town
scoreboard objectives remove tk.dig
scoreboard objectives remove tk.ogre
scoreboard objectives remove tk.zerg
scoreboard objectives remove tk.shop
scoreboard objectives remove tk.job
scoreboard objectives remove tk.jobsel
scoreboard objectives remove tk.menu
scoreboard objectives remove tk.mp
scoreboard objectives remove tk.mpmax
scoreboard objectives remove tk.cd
scoreboard objectives remove tk.use
scoreboard objectives remove tk.t2
scoreboard objectives remove tk.lv
scoreboard objectives remove tk.exp
scoreboard objectives remove tk.need
scoreboard objectives remove tk.gain
scoreboard objectives remove tk.q
scoreboard objectives remove tk.ready
scoreboard objectives remove tk.intro
scoreboard objectives remove tk.base
scoreboard objectives remove tk.tmp
scoreboard objectives remove tk.const
scoreboard objectives remove tk.flag
scoreboard objectives remove tk.t
scoreboard objectives remove tk.kills
scoreboard objectives remove tk.sleep
scoreboard objectives remove tk.bench
scoreboard objectives remove tk.death
scoreboard objectives remove tk.status
scoreboard objectives remove tk.help
scoreboard objectives remove tk.k.zombie
scoreboard objectives remove tk.k.husk
scoreboard objectives remove tk.k.drowned
scoreboard objectives remove tk.k.zombie_villager
scoreboard objectives remove tk.k.skeleton
scoreboard objectives remove tk.k.stray
scoreboard objectives remove tk.k.bogged
scoreboard objectives remove tk.k.spider
scoreboard objectives remove tk.k.cave_spider
scoreboard objectives remove tk.k.creeper
scoreboard objectives remove tk.k.slime
scoreboard objectives remove tk.k.magma_cube
scoreboard objectives remove tk.k.silverfish
scoreboard objectives remove tk.k.endermite
scoreboard objectives remove tk.k.enderman
scoreboard objectives remove tk.k.witch
scoreboard objectives remove tk.k.pillager
scoreboard objectives remove tk.k.vindicator
scoreboard objectives remove tk.k.evoker
scoreboard objectives remove tk.k.ravager
scoreboard objectives remove tk.k.vex
scoreboard objectives remove tk.k.phantom
scoreboard objectives remove tk.k.blaze
scoreboard objectives remove tk.k.ghast
scoreboard objectives remove tk.k.wither_skeleton
scoreboard objectives remove tk.k.piglin_brute
scoreboard objectives remove tk.k.hoglin
scoreboard objectives remove tk.k.zoglin
scoreboard objectives remove tk.k.guardian
scoreboard objectives remove tk.k.elder_guardian
scoreboard objectives remove tk.k.shulker
scoreboard objectives remove tk.k.breeze
scoreboard objectives remove tk.k.creaking
scoreboard objectives remove tk.k.warden
scoreboard objectives remove tk.k.piglin
scoreboard objectives remove tk.k.wither
scoreboard objectives remove tk.k.ender_dragon
scoreboard objectives remove tk.k.parched
scoreboard objectives remove tk.k.camel_husk
tellraw @s {"text":"つみきの勇者を 片づけました。datapack disable で 無効にしてください。","color":"yellow"}
