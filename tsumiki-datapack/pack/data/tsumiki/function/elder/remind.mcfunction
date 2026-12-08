execute if score @s tk.q matches 9.. run return run tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"村が どんどん にぎやかに なっていくのう。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"こまったことが あれば いつでも 来るのじゃぞ。","color":"white"}]
function tsumiki:quest/desc
execute if score @s tk.q matches 7 unless entity @e[type=minecraft:zombie,tag=tk.golem] run function tsumiki:boss/summon
