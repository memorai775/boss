execute store result score #r tk.tmp run random value 1..5
execute if score #r tk.tmp matches 1 run tellraw @s [{"text":"【町むすめ リナ】","color":"light_purple"},{"text":"南の 森の 地下には「まものの巣」が あるんだって。奥には 大きな オーガが いるらしいわ！","color":"white"}]
execute if score #r tk.tmp matches 2 run tellraw @s [{"text":"【町むすめ リナ】","color":"light_purple"},{"text":"地図屋の コンパさんは、宝の地図も 売ってるのよ。赤い バツじるしの 下を 掘ってみて！","color":"white"}]
execute if score #r tk.tmp matches 3 run tellraw @s [{"text":"【町むすめ リナ】","color":"light_purple"},{"text":"宿屋に とまると HPも MPも ぜんぶ 回復するの。マーサさんの シチューは 最高よ！","color":"white"}]
execute if score #r tk.tmp matches 4 run tellraw @s [{"text":"【町むすめ リナ】","color":"light_purple"},{"text":"道具屋で ゾンビの くさった肉や ほねを 買いとってくれるの。エメラルドを かせげるわ。","color":"white"}]
execute if score #r tk.tmp matches 5 run tellraw @s [{"text":"【町むすめ リナ】","color":"light_purple"},{"text":"夜は「いかずちボム」に 気をつけて！ 光る クリーパーは 爆発が 大きいの。","color":"white"}]
