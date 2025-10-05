# --- Calculates the length of a table (array part) ---
# This is a simplified implementation that gets the size of the value list.
# A full implementation would need to find the last integer key.

execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.LenOp.Operand.value

# (Logic for writing result is the same as for strings, so we reuse it)
scoreboard players operation #luamc luamc.calc.A *= #FLOAT_SCALE luamc.const
data modify storage luamc:vm data.Temp.MacroArgs.dest_reg set from storage luamc:vm data.Temp.LenOp.DestReg
execute store result storage luamc:vm data.Temp.MacroArgs.value int 1 run scoreboard players get #luamc luamc.calc.A
function luamc:lib/op/internal/len_write_result with storage luamc:vm data.Temp.MacroArgs