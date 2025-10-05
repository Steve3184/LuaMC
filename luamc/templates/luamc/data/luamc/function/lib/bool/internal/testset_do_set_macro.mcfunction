# Expected input (via `with storage`): {MacroArgs:{dest_reg:A}}
# Reads the value from Temp.TestArgs.Operand

$data modify storage luamc:vm data.Registers[$(dest_reg)] set from storage luamc:vm data.Temp.TestArgs.Operand