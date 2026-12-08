tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"……なんと！ ゴーレムを たおしたのか！","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"おぬしこそ 真の ビルダーじゃ。これを うけとってくれ。","color":"white"}]
give @s minecraft:diamond_pickaxe[custom_name={text:"ビルダーハンマー",color:"gold",italic:false},lore=[{text:"村を よみがえらせた あかし",color:"gray",italic:false}]] 1
scoreboard players add @s tk.gain 300
tellraw @s {"text":"300 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 8
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/8
