execute unless items entity @s container.* #tsumiki:good_swords unless items entity @s weapon.offhand #tsumiki:good_swords run return 0
execute if items entity @s armor.chest #tsumiki:good_chest run return run function tsumiki:quest/ready
execute if items entity @s container.* #tsumiki:good_chest run function tsumiki:quest/ready
