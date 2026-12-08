tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"空が……晴れていく。おぬしは 伝説の 勇者じゃ！","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"この 竜のつばさを 持っていけ。","color":"white"}]
give @s minecraft:elytra[custom_name={text:"竜のつばさ",color:"red",italic:false}] 1
give @s minecraft:firework_rocket 32
scoreboard players add @s tk.gain 500
tellraw @s {"text":"500 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 9
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/9
