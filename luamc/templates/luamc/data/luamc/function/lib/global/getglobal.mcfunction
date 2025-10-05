# --- Macro for GETGLOBAL ---
# Expected input (via `with storage`): {varname:"...", dest_reg:...}
# Defaults to nil if the global does not exist.

# 1. Set the destination register to nil by default.
# This handles cases where the global variable hasn't been set yet.
$data modify storage luamc:vm data.Registers[$(dest_reg)] set value {type:"nil", value:0}

# 2. Attempt to read the global. 
# The 'if data' check ensures we only copy if the path actually exists.
$execute if data storage luamc:vm data.Globals.$(varname) run data modify storage luamc:vm data.Registers[$(dest_reg)] set from storage luamc:vm data.Globals.$(varname)
