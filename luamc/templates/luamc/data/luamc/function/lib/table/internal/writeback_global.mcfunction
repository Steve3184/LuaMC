# --- Prepares and calls the global writeback macro ---

# 1. Get the variable name from the table's metadata.
data modify storage luamc:vm data.Temp.MacroArgs.varname set from storage luamc:vm data.Temp.TableOp.Table.__globalName
# 2. Call the macro to perform the dynamic write.
function luamc:lib/table/internal/writeback_global_macro with storage luamc:vm data.Temp.MacroArgs