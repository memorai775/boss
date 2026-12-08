tag @s add tk.init
scoreboard players set @s tk.lv 1
scoreboard players set @s tk.exp 0
scoreboard players set @s tk.gain 0
scoreboard players set @s tk.q 0
scoreboard players set @s tk.ready 0
scoreboard players set @s tk.intro 0
scoreboard players set @s tk.base 0
scoreboard players set @s tk.death 0
function tsumiki:exp/apply
execute unless score #elder tk.flag matches 1 run function tsumiki:npc/spawn
tellraw @s [{"text":"[つみきの勇者] ","color":"gold"},{"text":"近くの 村長ポルカに 右クリックで 話しかけよう！","color":"white"}]
scoreboard players set @s tk.job 0
scoreboard players set @s tk.mp 0
scoreboard players set @s tk.cd 0
scoreboard players set @s tk.town 0
scoreboard players set @s tk.dig 0
scoreboard players set @s tk.ogre 0
scoreboard players set @s tk.zerg 0
scoreboard players set @s tk.ice 0
scoreboard players set @s tk.phar 0
scoreboard players set @s tk.wind 0
execute unless score @s tk.pid matches 1.. run function tsumiki:ride/newpid
