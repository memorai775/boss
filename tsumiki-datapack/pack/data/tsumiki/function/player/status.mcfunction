scoreboard players set @s tk.status 0
function tsumiki:exp/need
tellraw @s {"text":"━━━━━━ つよさ ━━━━━━","color":"gold"}
tellraw @s [{"text":" なまえ　","color":"gray"},{"selector":"@s"}]
tellraw @s [{"text":" レベル　","color":"gray"},{"score":{"name":"@s","objective":"tk.lv"}}]
tellraw @s [{"text":" けいけんち　","color":"gray"},{"score":{"name":"@s","objective":"tk.exp"}},{"text":" / "},{"score":{"name":"@s","objective":"tk.need"}}]
execute store result score #t tk.tmp run scoreboard players get @s tk.lv
scoreboard players remove #t tk.tmp 1
tellraw @s [{"text":" レベルボーナス　","color":"gray"},{"text":"最大HP +"},{"score":{"name":"#t","objective":"tk.tmp"}},{"text":"（ハート半分×レベル）・攻撃力アップ"}]
function tsumiki:job/name
tellraw @s [{"text":" MP　","color":"gray"},{"score":{"name":"@s","objective":"tk.mp"},"color":"aqua"},{"text":" / "},{"score":{"name":"@s","objective":"tk.mpmax"}}]
function tsumiki:quest/name
tellraw @s {"text":"━━━━━━━━━━━━━━━━","color":"gold"}
