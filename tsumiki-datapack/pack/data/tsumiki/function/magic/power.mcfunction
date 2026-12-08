$scoreboard players set #p tk.tmp $(base)
scoreboard players operation #l tk.tmp = @s tk.lv
scoreboard players operation #l tk.tmp /= #2 tk.const
scoreboard players operation #p tk.tmp += #l tk.tmp
execute if score @s tk.job matches 2 run scoreboard players operation #p tk.tmp += #l tk.tmp
execute store result storage tsumiki:tmp p.d int 1 run scoreboard players get #p tk.tmp
