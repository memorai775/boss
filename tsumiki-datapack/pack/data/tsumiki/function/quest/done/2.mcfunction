tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"よい構えじゃ。けがを したら この やくそうを 使うのじゃぞ。","color":"white"}]
give @s minecraft:potion[potion_contents={potion:"minecraft:healing"},custom_name={text:"やくそう",color:"green",italic:false}] 2
scoreboard players add @s tk.gain 20
tellraw @s {"text":"20 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 3
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/3
