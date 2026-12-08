tellraw @s [{"text":" クエスト　","color":"gray"},{"text":"魔物を10体たおそう","color":"yellow"}]
scoreboard players operation #t tk.tmp = @s tk.kills
scoreboard players operation #t tk.tmp -= @s tk.base
tellraw @s [{"text":" すすみぐあい　","color":"gray"},{"score":{"name":"#t","objective":"tk.tmp"}},{"text":" / 10"}]
