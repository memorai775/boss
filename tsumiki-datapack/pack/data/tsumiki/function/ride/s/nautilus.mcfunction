summon minecraft:nautilus ~ ~ ~ {equipment:{saddle:{id:"minecraft:saddle",count:1}},drop_chances:{saddle:0.0f},Tags:["tk.mount","tk.newm","tk.m.nautilus"],PersistenceRequired:1b,CustomNameVisible:1b,CustomName:{text:"うみのノーチラス",color:"dark_aqua",bold:true}}
data modify entity @e[tag=tk.newm,limit=1] Owner set from entity @s UUID
