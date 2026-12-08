execute store result score #r tk.tmp run random value 1..4
execute if score #r tk.tmp matches 1 run tellraw @s [{"text":"【古代の語り部】","color":"dark_aqua"},{"text":"ここは かつて 栄えた 都 ルミナス……。王ゼルグは 死してなお 都を まもりつづけて おる。","color":"white"}]
execute if score #r tk.tmp matches 2 run tellraw @s [{"text":"【古代の語り部】","color":"dark_aqua"},{"text":"神殿の 祭壇に 近づけば、王が 目を さますであろう。王冠が 光れば いかずちが ふる。青い輪から はなれるのじゃ。","color":"white"}]
execute if score #r tk.tmp matches 3 run tellraw @s [{"text":"【古代の語り部】","color":"dark_aqua"},{"text":"王を しずめれば、この 都に ふたたび 光が もどるであろう……。","color":"white"}]
execute if score #r tk.tmp matches 4 run tellraw @s [{"text":"【古代の語り部】","color":"dark_aqua"},{"text":"こわれた 家々には、古代の 金貨が ねむっておる。亡霊たちに 気をつけてな。","color":"white"}]
