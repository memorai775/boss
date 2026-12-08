execute if score @s tk.job matches 1 run function tsumiki:job/name/1
execute if score @s tk.job matches 2 run function tsumiki:job/name/2
execute if score @s tk.job matches 3 run function tsumiki:job/name/3
execute if score @s tk.job matches 4 run function tsumiki:job/name/4
execute unless score @s tk.job matches 1.. run tellraw @s [{"text":" 役職　","color":"gray"},{"text":"まだ ない（村長に 話しかけよう）"}]
