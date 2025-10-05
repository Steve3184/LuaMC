data modify storage luamc:vm data.Temp.Arith.Result set value {type:"nil", value:0}
execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.Arith.A.value
execute store result score #luamc luamc.calc.B run data get storage luamc:vm data.Temp.Arith.B.value

scoreboard players operation #luamc luamc.calc.A /= #FLOAT_SCALE luamc.const
scoreboard players operation #luamc luamc.calc.B /= #FLOAT_SCALE luamc.const
scoreboard players operation #luamc luamc.calc.A /= #luamc luamc.calc.B
scoreboard players operation #luamc luamc.calc.A *= #FLOAT_SCALE luamc.const

data modify storage luamc:vm data.Temp.Arith.Result set value {type:"number", value:0}
execute store result storage luamc:vm data.Temp.Arith.Result.value int 1 run scoreboard players get #luamc luamc.calc.A