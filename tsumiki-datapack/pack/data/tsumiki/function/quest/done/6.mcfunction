tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"りっぱな 装備じゃ。これなら ゴーレムとも 戦えよう。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"この 盾も 持っていけ。","color":"white"}]
give @s minecraft:shield 1
scoreboard players add @s tk.gain 80
tellraw @s {"text":"80 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 7
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/7
