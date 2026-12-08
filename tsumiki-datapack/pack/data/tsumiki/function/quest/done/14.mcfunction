tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"王の 魂は しずまったようじゃ。砂漠にも 平和が もどろう。","color":"white"}]
give @s minecraft:gold_block 6
scoreboard players add @s tk.gain 400
tellraw @s {"text":"400 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 15
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/15
