# --- Handles the setup for a Lua function call (v4) ---

# 1. Push current state to the Call Stack
scoreboard players set #luamc luamc.Temp.return_pc 0
execute store result score #luamc luamc.Temp.return_pc run scoreboard players get #luamc luamc_pc
scoreboard players add #luamc luamc.Temp.return_pc 1

data modify storage luamc:vm data.CallStack append value {return_pc:0, result_reg_base:0, num_results:0, OldRegisters:[], OldConstants:[], OldProtoID:""}
execute store result storage luamc:vm data.CallStack[-1].return_pc int 1.0 run scoreboard players get #luamc luamc.Temp.return_pc
# DO NOT increment the main luamc_pc here. Let the default incrementer do its job if this weren't a jump.
# But since it IS a jump, the default incrementer will be skipped anyway. The key is to save PC+1.
# ... (the rest of setting OldRegisters, CallInfo, etc.)
data modify storage luamc:vm data.CallStack[-1].OldRegisters set from storage luamc:vm data.Registers
data modify storage luamc:vm data.CallStack[-1].OldConstants set from storage luamc:vm data.Constants
data modify storage luamc:vm data.CallStack[-1].OldProtoID set from storage luamc:vm data.CurrentProtoID
data modify storage luamc:vm data.CallStack[-1].result_reg_base set from storage luamc:vm data.Temp.CallInfo.result_reg_base
data modify storage luamc:vm data.CallStack[-1].num_results set from storage luamc:vm data.Temp.CallInfo.num_results

# 2. Setup the new function's environment
# ... (this part is correct)
data modify storage luamc:vm data.Temp.MacroArgs.proto_id set from storage luamc:vm data.Temp.Callable.proto_id
function luamc:vm/internal/call_setup_frame_macro with storage luamc:vm data.Temp.MacroArgs

# 3. Update state and jump
# ... (this part is correct)
data modify storage luamc:vm data.CurrentProtoID set from storage luamc:vm data.Temp.Callable.proto_id
function luamc:vm/dispatch_proto_jump
scoreboard players set #luamc luamc.flags 1