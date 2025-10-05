# --- Calculates the length of a string ---

# 1. Get the string length and store it in a scoreboard
execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.LenOp.Operand.value

# 2. Store the result as a new Lua number NBT object.
#    We MUST scale the length value to be consistent with our number representation.
scoreboard players operation #luamc luamc.calc.A *= #FLOAT_SCALE luamc.const
data modify storage luamc:vm data.Temp.MacroArgs.dest_reg set from storage luamc:vm data.Temp.LenOp.DestReg
execute store result storage luamc:vm data.Temp.MacroArgs.value int 1 run scoreboard players get #luamc luamc.calc.A
function luamc:lib/op/internal/len_write_result with storage luamc:vm data.Temp.MacroArgs