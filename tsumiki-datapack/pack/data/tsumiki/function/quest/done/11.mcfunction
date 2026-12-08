tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"巣の主を たおしたか！ これで 魔物も へるじゃろう。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"ダイヤモンドを 持っていけ。","color":"white"}]
give @s minecraft:diamond 3
scoreboard players add @s tk.gain 300
tellraw @s {"text":"300 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 12
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/12
