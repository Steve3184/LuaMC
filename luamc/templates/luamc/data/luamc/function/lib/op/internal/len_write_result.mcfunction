# --- Macro to write the LEN result to the destination register ---
# Expects {MacroArgs:{dest_reg:..., value:...}}

$data modify storage luamc:vm data.Registers[$(dest_reg)] set value {type:"number", value:$(value)}