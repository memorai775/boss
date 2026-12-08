scoreboard objectives add tk.lv dummy {"text":"レベル","color":"gold"}
scoreboard objectives add tk.exp dummy
scoreboard objectives add tk.need dummy
scoreboard objectives add tk.gain dummy
scoreboard objectives add tk.q dummy
scoreboard objectives add tk.ready dummy
scoreboard objectives add tk.intro dummy
scoreboard objectives add tk.base dummy
scoreboard objectives add tk.tmp dummy
scoreboard objectives add tk.const dummy
scoreboard objectives add tk.flag dummy
scoreboard objectives add tk.t dummy
scoreboard objectives add tk.kills minecraft.custom:minecraft.mob_kills
scoreboard objectives add tk.sleep minecraft.custom:minecraft.sleep_in_bed
scoreboard objectives add tk.bench minecraft.used:minecraft.crafting_table
scoreboard objectives add tk.death deathCount
scoreboard objectives add tk.status trigger
scoreboard objectives add tk.help trigger
scoreboard objectives add tk.k.zombie minecraft.killed:minecraft.zombie
scoreboard objectives add tk.k.husk minecraft.killed:minecraft.husk
scoreboard objectives add tk.k.drowned minecraft.killed:minecraft.drowned
scoreboard objectives add tk.k.zombie_villager minecraft.killed:minecraft.zombie_villager
scoreboard objectives add tk.k.skeleton minecraft.killed:minecraft.skeleton
scoreboard objectives add tk.k.stray minecraft.killed:minecraft.stray
scoreboard objectives add tk.k.bogged minecraft.killed:minecraft.bogged
scoreboard objectives add tk.k.spider minecraft.killed:minecraft.spider
scoreboard objectives add tk.k.cave_spider minecraft.killed:minecraft.cave_spider
scoreboard objectives add tk.k.creeper minecraft.killed:minecraft.creeper
scoreboard objectives add tk.k.slime minecraft.killed:minecraft.slime
scoreboard objectives add tk.k.magma_cube minecraft.killed:minecraft.magma_cube
scoreboard objectives add tk.k.silverfish minecraft.killed:minecraft.silverfish
scoreboard objectives add tk.k.endermite minecraft.killed:minecraft.endermite
scoreboard objectives add tk.k.enderman minecraft.killed:minecraft.enderman
scoreboard objectives add tk.k.witch minecraft.killed:minecraft.witch
scoreboard objectives add tk.k.pillager minecraft.killed:minecraft.pillager
scoreboard objectives add tk.k.vindicator minecraft.killed:minecraft.vindicator
scoreboard objectives add tk.k.evoker minecraft.killed:minecraft.evoker
scoreboard objectives add tk.k.ravager minecraft.killed:minecraft.ravager
scoreboard objectives add tk.k.vex minecraft.killed:minecraft.vex
scoreboard objectives add tk.k.phantom minecraft.killed:minecraft.phantom
scoreboard objectives add tk.k.blaze minecraft.killed:minecraft.blaze
scoreboard objectives add tk.k.ghast minecraft.killed:minecraft.ghast
scoreboard objectives add tk.k.wither_skeleton minecraft.killed:minecraft.wither_skeleton
scoreboard objectives add tk.k.piglin_brute minecraft.killed:minecraft.piglin_brute
scoreboard objectives add tk.k.hoglin minecraft.killed:minecraft.hoglin
scoreboard objectives add tk.k.zoglin minecraft.killed:minecraft.zoglin
scoreboard objectives add tk.k.guardian minecraft.killed:minecraft.guardian
scoreboard objectives add tk.k.elder_guardian minecraft.killed:minecraft.elder_guardian
scoreboard objectives add tk.k.shulker minecraft.killed:minecraft.shulker
scoreboard objectives add tk.k.breeze minecraft.killed:minecraft.breeze
scoreboard objectives add tk.k.creaking minecraft.killed:minecraft.creaking
scoreboard objectives add tk.k.warden minecraft.killed:minecraft.warden
scoreboard objectives add tk.k.piglin minecraft.killed:minecraft.piglin
scoreboard objectives add tk.k.wither minecraft.killed:minecraft.wither
scoreboard objectives add tk.k.ender_dragon minecraft.killed:minecraft.ender_dragon
scoreboard objectives add tk.k.parched minecraft.killed:minecraft.parched
scoreboard objectives add tk.k.camel_husk minecraft.killed:minecraft.camel_husk
scoreboard players set #2 tk.const 2
scoreboard players set #3 tk.const 3
scoreboard players set #4 tk.const 4
scoreboard players set #6 tk.const 6
scoreboard players set #7 tk.const 7
scoreboard players set #8 tk.const 8
scoreboard players set #9 tk.const 9
scoreboard players set #10 tk.const 10
scoreboard players set #12 tk.const 12
scoreboard players set #14 tk.const 14
scoreboard players set #15 tk.const 15
scoreboard players set #18 tk.const 18
scoreboard players set #20 tk.const 20
scoreboard players set #25 tk.const 25
scoreboard players set #40 tk.const 40
scoreboard players set #120 tk.const 120
scoreboard players set #200 tk.const 200
scoreboard players set #400 tk.const 400
scoreboard players set #800 tk.const 800
scoreboard objectives setdisplay sidebar tk.lv
bossbar add tsumiki:golem {"text":"しじまのゴーレム","color":"dark_purple"}
bossbar set tsumiki:golem color purple
bossbar set tsumiki:golem style notched_10
bossbar set tsumiki:golem max 220
schedule function tsumiki:loop 10t replace
tellraw @a [{"text":"[つみきの勇者] ","color":"gold"},{"text":"データパックを 読みこみました。","color":"white"},{"text":" /trigger tk.help","color":"aqua","click_event":{"action":"run_command","command":"/trigger tk.help"}},{"text":" で あそびかた","color":"white"}]
scoreboard objectives add tk.job dummy
scoreboard objectives add tk.jobsel trigger
scoreboard objectives add tk.menu trigger
scoreboard objectives add tk.mp dummy
scoreboard objectives add tk.mpmax dummy
scoreboard objectives add tk.cd dummy
scoreboard objectives add tk.use minecraft.used:minecraft.carrot_on_a_stick
scoreboard objectives add tk.t2 dummy
scoreboard players set #2 tk.const 2
bossbar add tsumiki:dragon {"text":"空の覇者 ヴァルガ","color":"dark_red"}
bossbar set tsumiki:dragon color red
bossbar set tsumiki:dragon style notched_12
bossbar set tsumiki:dragon max 360
scoreboard objectives add tk.town dummy
scoreboard objectives add tk.dig dummy
scoreboard objectives add tk.ogre dummy
scoreboard objectives add tk.zerg dummy
scoreboard objectives add tk.shop trigger
bossbar add tsumiki:dboss {"text":"ボス","color":"red"}
bossbar set tsumiki:dboss color red
bossbar set tsumiki:dboss style notched_10
scoreboard objectives add tk.ice dummy
scoreboard objectives add tk.phar dummy
scoreboard objectives add tk.wind dummy
scoreboard objectives add tk.pid dummy
scoreboard players set #8 tk.const 8
