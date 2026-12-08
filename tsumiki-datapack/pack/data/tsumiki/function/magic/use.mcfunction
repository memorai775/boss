scoreboard players set @s tk.use 0
execute if items entity @s weapon.mainhand *[custom_data~{tk_ride:1b,rid:"horse"}] run return run function tsumiki:ride/use {rid:"horse"}
execute if items entity @s weapon.mainhand *[custom_data~{tk_ride:1b,rid:"camel"}] run return run function tsumiki:ride/use {rid:"camel"}
execute if items entity @s weapon.mainhand *[custom_data~{tk_ride:1b,rid:"bonehorse"}] run return run function tsumiki:ride/use {rid:"bonehorse"}
execute if items entity @s weapon.mainhand *[custom_data~{tk_ride:1b,rid:"nautilus"}] run return run function tsumiki:ride/use {rid:"nautilus"}
execute if items entity @s weapon.mainhand *[custom_data~{tk_ride:1b,rid:"whale"}] run return run function tsumiki:ride/use {rid:"whale"}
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
execute if items entity @s weapon.mainhand *[custom_data~{id:"wolves"}] run function tsumiki:magic/try {id:"wolves",mp:8,cd:60,job:5,jn:"まものつかい",name:"おおかみよび",color:"green"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"golem"}] run function tsumiki:magic/try {id:"golem",mp:16,cd:200,job:5,jn:"まものつかい",name:"ゴーレムよび",color:"white"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"stampede"}] run function tsumiki:magic/try {id:"stampede",mp:26,cd:160,job:5,jn:"まものつかい",name:"けものの大行進",color:"gold"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"shadow"}] run function tsumiki:magic/try {id:"shadow",mp:5,cd:20,job:6,jn:"とうぞく",name:"かげぬい",color:"dark_purple"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"vanish"}] run function tsumiki:magic/try {id:"vanish",mp:12,cd:200,job:6,jn:"とうぞく",name:"すがたけし",color:"gray"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"steal"}] run function tsumiki:magic/try {id:"steal",mp:14,cd:60,job:6,jn:"とうぞく",name:"ぬすむ",color:"gold"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"dbreath"}] run function tsumiki:magic/try {id:"dbreath",mp:6,cd:16,job:7,jn:"りゅうきし",name:"りゅうのいぶき",color:"red"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"dive"}] run function tsumiki:magic/try {id:"dive",mp:12,cd:40,job:7,jn:"りゅうきし",name:"ドラゴンダイブ",color:"dark_red"}
execute if items entity @s weapon.mainhand *[custom_data~{id:"tornado"}] run function tsumiki:magic/try {id:"tornado",mp:26,cd:120,job:7,jn:"りゅうきし",name:"ほのおのたつまき",color:"gold"}
tag @s remove tk.caster
