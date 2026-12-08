tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"たのもしい！ その調子じゃ。やくそうを 持っていきなさい。","color":"white"}]
give @s minecraft:potion[potion_contents={potion:"minecraft:healing"},custom_name={text:"やくそう",color:"green",italic:false}] 3
scoreboard players add @s tk.gain 60
tellraw @s {"text":"60 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 6
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/6
