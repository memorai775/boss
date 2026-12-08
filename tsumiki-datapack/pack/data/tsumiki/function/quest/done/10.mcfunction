tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"ほっほう、ほんとうに 宝が あったとは！","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"わしからも 金のりんごを あげよう。","color":"white"}]
give @s minecraft:golden_apple 2
scoreboard players add @s tk.gain 120
tellraw @s {"text":"120 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 11
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/11
