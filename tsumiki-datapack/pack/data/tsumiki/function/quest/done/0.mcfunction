tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"おお、りっぱな 原木じゃ！ 夜道の おともに たいまつを あげよう。","color":"white"}]
give @s minecraft:torch 16
scoreboard players add @s tk.gain 10
tellraw @s {"text":"10 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 1
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/1
