# Implements the 'Less or Equal' operation.
execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.Arith.A.value
execute store result score #luamc luamc.calc.B run data get storage luamc:vm data.Temp.Arith.B.value
scoreboard players set #luamc luamc.flags.cond_result 0
execute if score #luamc luamc.calc.A <= #luamc luamc.calc.B run scoreboard players set #luamc luamc.flags.cond_result 1