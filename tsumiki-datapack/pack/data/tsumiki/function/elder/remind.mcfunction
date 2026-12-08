execute if score @s tk.q matches 17.. run tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"村が どんどん にぎやかに なっていくのう。","color":"white"}]
execute unless score @s tk.q matches 17.. run function tsumiki:elder/remind_q
tellraw @s [{"text":"　"},{"text":"[役職を かえる]","color":"aqua","click_event":{"action":"run_command","command":"/trigger tk.menu"}}]
execute unless score @s tk.job matches 1.. run function tsumiki:job/ask
