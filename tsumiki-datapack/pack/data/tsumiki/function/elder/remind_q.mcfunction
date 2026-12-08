tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"こまったことが あれば いつでも 来るのじゃぞ。","color":"white"}]
function tsumiki:quest/desc
execute if score @s tk.q matches 7 unless entity @e[type=minecraft:zombie,tag=tk.golem] run function tsumiki:boss/summon
execute if score @s tk.q matches 8 unless entity @e[type=minecraft:phantom,tag=tk.dragon] run function tsumiki:dragon/summon
execute if score @s tk.q matches 9 run tellraw @s [{"text":"　"},{"text":"[地図を もう一度 もらう]","color":"gold","click_event":{"action":"run_command","command":"/trigger tk.shop set 11"}}]
execute if score @s tk.q matches 10 run tellraw @s [{"text":"　"},{"text":"[地図を もう一度 もらう]","color":"gold","click_event":{"action":"run_command","command":"/trigger tk.shop set 12"}}]
execute if score @s tk.q matches 11 run tellraw @s [{"text":"　"},{"text":"[地図を もう一度 もらう]","color":"gold","click_event":{"action":"run_command","command":"/trigger tk.shop set 13"}}]
execute if score @s tk.q matches 12 run tellraw @s [{"text":"　"},{"text":"[地図を もう一度 もらう]","color":"gold","click_event":{"action":"run_command","command":"/trigger tk.shop set 14"}}]
execute if score @s tk.q matches 13 run tellraw @s [{"text":"　"},{"text":"[地図を もう一度 もらう]","color":"gold","click_event":{"action":"run_command","command":"/trigger tk.shop set 15"}}]
execute if score @s tk.q matches 14 run tellraw @s [{"text":"　"},{"text":"[地図を もう一度 もらう]","color":"gold","click_event":{"action":"run_command","command":"/trigger tk.shop set 16"}}]
execute if score @s tk.q matches 15 run tellraw @s [{"text":"　"},{"text":"[地図を もう一度 もらう]","color":"gold","click_event":{"action":"run_command","command":"/trigger tk.shop set 17"}}]
