execute if score @s tk.lv matches 50.. run return 0
function tsumiki:exp/need
execute if score @s tk.exp >= @s tk.need run function tsumiki:exp/levelup
