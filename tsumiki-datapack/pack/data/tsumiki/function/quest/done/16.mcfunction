tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"ここは もう りっぱな 村じゃ！ ほんとうに ありがとう、ビルダーよ。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"これは 村からの お礼じゃ。","color":"white"}]
give @s minecraft:emerald 16
give @s minecraft:golden_apple 2
scoreboard players add @s tk.gain 150
tellraw @s {"text":"150 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 17
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"これからは 村を 思うままに 広げておくれ。わしは いつでも ここに おるぞ。","color":"white"}]
tellraw @s {"text":"★ すべての クエストを 達成した！ おめでとう！","color":"gold"}
