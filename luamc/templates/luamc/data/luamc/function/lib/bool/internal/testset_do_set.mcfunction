# --- Macro for the SET part of TESTSET ---
# Expected input: Reads TestArgs from Temp to get destination register A

# This needs to be a macro because the destination register is dynamic.
data modify storage luamc:vm data.Temp.MacroArgs.dest_reg set from storage luamc:vm data.Temp.TestArgs.A
function luamc:lib/bool/internal/testset_do_set_macro with storage luamc:vm data.Temp.MacroArgs