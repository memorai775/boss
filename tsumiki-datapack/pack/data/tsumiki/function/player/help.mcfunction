scoreboard players set @s tk.help 0
tellraw @s {"text":"━━━━ つみきの勇者 あそびかた ━━━━","color":"gold"}
tellraw @s {"text":"・村長ポルカに 右クリックで 話しかけると クエストが もらえる","color":"aqua"}
tellraw @s {"text":"・クエストを 達成したら 村長に 報告すると ごほうびと けいけんち","color":"aqua"}
tellraw @s {"text":"・魔物を たおすと けいけんち。レベルが 上がると 最大HPと 攻撃力が 上がる","color":"aqua"}
tellraw @s {"text":"・まれに 光る「きんいろぷるキューブ」が いる。たおすと 大量の けいけんち！","color":"aqua"}
tellraw @s [{"text":"・つよさを見る： ","color":"aqua"},{"text":"[/trigger tk.status]","color":"yellow","click_event":{"action":"run_command","command":"/trigger tk.status"}}]
tellraw @s {"text":"・村長が いなくなったら（OP）/function tsumiki:elder_here","color":"gray"}
tellraw @s {"text":"・役職（せんし／まほうつかい／そうりょ／かりゅうど）を えらぶと わざの アイテムが もらえる。手に持って 右クリック！","color":"aqua"}
tellraw @s {"text":"・Lv5 と Lv12 で あたらしい わざを おぼえる。MPは 時間で 回復","color":"aqua"}
tellraw @s {"text":"・夜空には 炎の ひりゅう、地上には 光る 強敵（ほのおの騎士・こおりの射手・どくぐもの女王）が あらわれる","color":"aqua"}
tellraw @s [{"text":"・役職を えらぶ／かえる： ","color":"aqua"},{"text":"[/trigger tk.menu]","color":"yellow","click_event":{"action":"run_command","command":"/trigger tk.menu"}}]
tellraw @s {"text":"・世界には「交易の町」「まものの巣（ダンジョン）」「古代都市」「宝のありか」が ある。地図は 村長や 町の地図屋から","color":"aqua"}
tellraw @s {"text":"・町では 武器屋・防具屋・道具屋で エメラルドと 交換。宿屋で 全回復、教会で どく消し","color":"aqua"}
tellraw @s {"text":"・ゴブリン・ほねの騎士・さまよう亡霊・いかずちボム・ミミック などの 魔物も いる","color":"aqua"}
tellraw @s {"text":"━━━━━━━━━━━━━━━━","color":"gold"}
