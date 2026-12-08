scoreboard players set @s tk.help 0
tellraw @s {"text":"━━━━ つみきの勇者 あそびかた ━━━━","color":"gold"}
tellraw @s {"text":"・村長ポルカに 右クリックで 話しかけると クエストが もらえる","color":"aqua"}
tellraw @s {"text":"・クエストを 達成したら 村長に 報告すると ごほうびと けいけんち","color":"aqua"}
tellraw @s {"text":"・魔物を たおすと けいけんち。レベルが 上がると 最大HPと 攻撃力が 上がる","color":"aqua"}
tellraw @s {"text":"・まれに 光る「きんいろぷるキューブ」が いる。たおすと 大量の けいけんち！","color":"aqua"}
tellraw @s [{"text":"・つよさを見る： ","color":"aqua"},{"text":"[/trigger tk.status]","color":"yellow","click_event":{"action":"run_command","command":"/trigger tk.status"}}]
tellraw @s {"text":"・村長が いなくなったら（OP）/function tsumiki:elder_here","color":"gray"}
tellraw @s {"text":"━━━━━━━━━━━━━━━━","color":"gold"}
