# --- Macro for SETGLOBAL ---
# Expected input (via `with storage`): {varname:"..."}
# Reads the value to set from luamc:vm data.Temp.GlobalOpValue

# Dynamically modifies a field in the Globals table using the provided varname.
$data modify storage luamc:vm data.Globals.$(varname) set from storage luamc:vm data.Temp.GlobalOpValue