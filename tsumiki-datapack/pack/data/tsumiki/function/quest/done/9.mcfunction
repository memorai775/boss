tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"町は どうじゃった？ エメラルドが あれば 強い 武器も 買えるぞ。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"おこづかいじゃ。","color":"white"}]
give @s minecraft:emerald 10
scoreboard players add @s tk.gain 100
tellraw @s {"text":"100 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 10
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/10
