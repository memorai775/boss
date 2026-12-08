tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"空まで 制したか！ もう おぬしに 行けぬ 場所は ないのう。","color":"white"}]
give @s minecraft:netherite_ingot 1
scoreboard players add @s tk.gain 450
tellraw @s {"text":"450 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 16
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/16
