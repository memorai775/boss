scoreboard players set @s tk.use 0
execute unless items entity @s weapon.mainhand *[custom_data~{tk_spell:1b}] run return 0
tag @s add tk.caster
execute if items entity @s weapon.mainhand *[custom_data~{id:"fire"}] run function tsumiki:magic/try {id:"fire",mp:5,cd:10,job:2,jn:"まほうつかい",name:"ほのおの矢",color:"red"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"thunder"}] run function tsumiki:magic/try {id:"thunder",mp:12,cd:24,job:2,jn:"まほうつかい",name:"いかずちの槍",color:"yellow"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"meteor"}] run function tsumiki:magic/try {id:"meteor",mp:28,cd:60,job:2,jn:"まほうつかい",name:"りゅうせいぐん",color:"gold"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"heal"}] run function tsumiki:magic/try {id:"heal",mp:6,cd:20,job:3,jn:"そうりょ",name:"いやしの光",color:"green"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"guard"}] run function tsumiki:magic/try {id:"guard",mp:12,cd:60,job:3,jn:"そうりょ",name:"まもりの祈り",color:"aqua"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"holy"}] run function tsumiki:magic/try {id:"holy",mp:24,cd:40,job:3,jn:"そうりょ",name:"ひかりの柱",color:"white"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"spin"}] run function tsumiki:magic/try {id:"spin",mp:6,cd:16,job:1,jn:"せんし",name:"かいてん斬り",color:"red"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"warcry"}] run function tsumiki:magic/try {id:"warcry",mp:10,cd:60,job:1,jn:"せんし",name:"おたけび",color:"gold"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"quake"}] run function tsumiki:magic/try {id:"quake",mp:20,cd:40,job:1,jn:"せんし",name:"だいちわり",color:"dark_red"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"pierce"}] run function tsumiki:magic/try {id:"pierce",mp:5,cd:8,job:4,jn:"かりゅうど",name:"つらぬきの矢",color:"green"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"wind"}] run function tsumiki:magic/try {id:"wind",mp:8,cd:40,job:4,jn:"かりゅうど",name:"かぜのステップ",color:"white"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"rain"}] run function tsumiki:magic/try {id:"rain",mp:22,cd:50,job:4,jn:"かりゅうど",name:"やのあめ",color:"yellow"}
tag @s remove tk.caster
