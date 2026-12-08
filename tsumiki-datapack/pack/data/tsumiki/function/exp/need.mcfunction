scoreboard players operation @s tk.need = @s tk.lv
scoreboard players operation @s tk.need *= @s tk.lv
scoreboard players operation @s tk.need *= #4 tk.const
scoreboard players operation #t tk.tmp = @s tk.lv
scoreboard players operation #t tk.tmp *= #6 tk.const
scoreboard players operation @s tk.need += #t tk.tmp
