tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"うむ！ これで いろいろな 道具が 作れるぞ。 はらが へっては 何も できん。パンを 持っていけ。","color":"white"}]
give @s minecraft:bread 6
scoreboard players add @s tk.gain 15
tellraw @s {"text":"15 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 2
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/2
