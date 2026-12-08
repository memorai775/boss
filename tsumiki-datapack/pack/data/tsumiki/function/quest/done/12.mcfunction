tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"……王の 魂は しずまったか。おぬしは まことの 勇者じゃ。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"この 古代の 王冠を うけとってくれ。","color":"white"}]
give @s minecraft:netherite_ingot 1
give @s minecraft:golden_helmet[custom_name={text:"古代王の冠",color:"aqua",italic:false},enchantments={"minecraft:protection":4,"minecraft:unbreaking":3},unbreakable={}] 1
scoreboard players add @s tk.gain 600
tellraw @s {"text":"600 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 13
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/13
