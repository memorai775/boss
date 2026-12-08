execute store result score #got tk.tmp run loot give @s loot tsumiki:map/icecastle
execute if score #got tk.tmp matches 0 run tellraw @s {"text":"……近くには 見つからなかったようだ。（地図をもらえなかった）","color":"gray"}
execute if score #got tk.tmp matches 0 run return fail
tellraw @s [{"text":"》 ","color":"gold"},{"text":"こおりの城への地図","color":"aqua","bold":true},{"text":" を 手に入れた！","color":"white"}]
playsound minecraft:item.book.page_turn player @s ~ ~ ~ 1 1
return 1
