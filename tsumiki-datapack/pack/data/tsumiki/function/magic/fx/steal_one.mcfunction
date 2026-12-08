function tsumiki:magic/hurt with storage tsumiki:tmp p
loot spawn ~ ~1 ~ loot tsumiki:steal
particle minecraft:totem_of_undying ~ ~1 ~ 0.3 0.4 0.3 0.4 30 force
particle minecraft:crit ~ ~1 ~ 0.3 0.4 0.3 0.4 30 force
playsound minecraft:entity.item.pickup player @a ~ ~ ~ 1 0.6
playsound minecraft:block.note_block.bell player @a ~ ~ ~ 1 1.6
tellraw @a[tag=tk.caster] {"text":"なにかを ぬすんだ！","color":"gold"}
