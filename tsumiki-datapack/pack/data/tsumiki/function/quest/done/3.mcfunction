tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"見事な 家じゃ！ これで 夜も ひと安心じゃな。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"ベッドも 置くと よい。ひとつ 持っていきなさい。","color":"white"}]
give @s minecraft:white_bed 1
scoreboard players add @s tk.gain 40
tellraw @s {"text":"40 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 4
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/4
