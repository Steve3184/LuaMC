# --- Implements GETTABLE ---
# Expects input in Temp.TableOp: {Table:{...}, Key:{...}, DestReg:...}

# 1. Default the destination register to nil
data modify storage luamc:vm data.Temp.MacroArgs.dest_reg set from storage luamc:vm data.Temp.TableOp.DestReg
function luamc:lib/table/internal/set_dest_reg_nil with storage luamc:vm data.Temp.MacroArgs

# 2. Initialize loop variables
scoreboard players set #luamc luamc.flags.found_key 0
data modify storage luamc:vm data.Temp.MacroArgs.key set from storage luamc:vm data.Temp.TableOp.Key
data modify storage luamc:vm data.Temp.Arith.A set value {}
function luamc:lib/table/internal/get_key with storage luamc:vm data.Temp.MacroArgs
