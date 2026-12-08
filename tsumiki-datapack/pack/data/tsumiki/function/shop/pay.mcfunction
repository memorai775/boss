execute store result score #e tk.tmp run clear @s minecraft:emerald 0
execute if score #e tk.tmp < #p tk.tmp run return fail
execute store result storage tsumiki:tmp pay.n int 1 run scoreboard players get #p tk.tmp
function tsumiki:shop/clear with storage tsumiki:tmp pay
return 1
