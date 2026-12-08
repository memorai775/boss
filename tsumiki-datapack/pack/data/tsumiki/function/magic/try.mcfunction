$execute unless score @s tk.job matches $(job) run return run title @s actionbar {"text":"この わざは $(jn) にしか 使えない","color":"gray"}
execute if score @s tk.cd matches 1.. run return run title @s actionbar {"text":"まだ つかえない……","color":"gray"}
$scoreboard players set #need tk.tmp $(mp)
execute if score @s tk.mp < #need tk.tmp run return run title @s actionbar {"text":"MPが たりない！","color":"red"}
scoreboard players operation @s tk.mp -= #need tk.tmp
$scoreboard players set @s tk.cd $(cd)
$tellraw @a[distance=..24] [{"selector":"@s","color":"yellow"},{"text":" は "},{"text":"$(name)","color":"$(color)","bold":true},{"text":" を はなった！"}]
$function tsumiki:magic/s/$(id)
function tsumiki:magic/mpbar
