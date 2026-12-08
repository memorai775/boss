tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"よく 眠れたかの？ 朝の 村は 気持ちが いいじゃろう。","color":"white"}]
tellraw @s [{"text":"【村長ポルカ】","color":"gold"},{"text":"鉄を 少し 分けてやろう。","color":"white"}]
give @s minecraft:iron_ingot 5
scoreboard players add @s tk.gain 30
tellraw @s {"text":"30 の けいけんちを もらった。","color":"green"}
scoreboard players set @s tk.q 5
playsound minecraft:entity.villager.celebrate neutral @s ~ ~ ~ 1 1
function tsumiki:quest/start/5
