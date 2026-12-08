tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"雪どけの 知らせが とどいたぞ！ さすがじゃ。","color":"white"}]
give @s minecraft:diamond 4
scoreboard players add @s tk.gain 350
tellraw @s {"text":"350 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 14
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/14
