tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"こまったことが あれば いつでも 来るのじゃぞ。","color":"white"}]
function tsumiki:quest/desc
execute if score @s tk.q matches 7 unless entity @e[type=minecraft:zombie,tag=tk.golem] run function tsumiki:boss/summon
execute if score @s tk.q matches 8 unless entity @e[type=minecraft:phantom,tag=tk.dragon] run function tsumiki:dragon/summon
