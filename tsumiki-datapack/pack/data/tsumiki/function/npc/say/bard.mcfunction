execute store result score #r tk.tmp run random value 1..5
execute if score #r tk.tmp matches 1 run tellraw @s [{"text":"【吟遊詩人 ソラ】","color":"light_purple"},{"text":"♪ 東の 空に ヴァルガ 舞い、炎の 雨が 大地を こがす～","color":"white"}]
execute if score #r tk.tmp matches 2 run tellraw @s [{"text":"【吟遊詩人 ソラ】","color":"light_purple"},{"text":"♪ 古代の 都 ルミナス、王は 亡霊と ともに ねむる～ 王冠に いかずち やどり～","color":"white"}]
execute if score #r tk.tmp matches 3 run tellraw @s [{"text":"【吟遊詩人 ソラ】","color":"light_purple"},{"text":"♪ 宝箱には ご用心～ ときどき 牙を むく ミミック～","color":"white"}]
execute if score #r tk.tmp matches 4 run tellraw @s [{"text":"【吟遊詩人 ソラ】","color":"light_purple"},{"text":"♪ ほねの 騎士は 盾を かまえ、ゴブリンは むれで おそいかかる～","color":"white"}]
execute if score #r tk.tmp matches 5 run tellraw @s [{"text":"【吟遊詩人 ソラ】","color":"light_purple"},{"text":"旅の 話を 歌に するのが ぼくの 仕事さ。きみの 冒険も いつか 歌に しよう！","color":"white"}]
