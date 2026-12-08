tellraw @s [{"text":" クエスト　","color":"gray"},{"text":"原木を16こ集めよう","color":"yellow"}]
execute store result score #t tk.tmp if items entity @s container.* #minecraft:logs
tellraw @s [{"text":" すすみぐあい　","color":"gray"},{"score":{"name":"#t","objective":"tk.tmp"}},{"text":" / 16"}]
