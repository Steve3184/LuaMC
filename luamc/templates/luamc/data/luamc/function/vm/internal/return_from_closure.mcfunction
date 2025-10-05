# --- Handles returning from a closure ---
# This is only called when the CallStack is not empty.

# 1. Pop the last frame from the Call Stack into Temp storage
data modify storage luamc:vm data.Temp.StackFrame set from storage luamc:vm data.CallStack[-1]
data remove storage luamc:vm data.CallStack[-1]

# 2. Check if any return values need to be copied
execute store result score #luamc luamc.Temp.num_returns run data get storage luamc:vm data.Temp.ReturnInfo.num_returns

# 3. If num_returns > 0, prepare and call the copy macro
#    [FIX] Replaced invalid 'run block' with a chain of conditional executes.
execute if score #luamc luamc.Temp.num_returns matches 1.. run data modify storage luamc:vm data.Temp.MacroArgs.start_reg set from storage luamc:vm data.Temp.ReturnInfo.start_reg
execute if score #luamc luamc.Temp.num_returns matches 1.. run data modify storage luamc:vm data.Temp.MacroArgs.result_reg_base set from storage luamc:vm data.Temp.StackFrame.result_reg_base
execute if score #luamc luamc.Temp.num_returns matches 1.. run function luamc:vm/internal/copy_return_value with storage luamc:vm data.Temp.MacroArgs

# 4. Restore the old state (Registers, Constants, ProtoID)
data modify storage luamc:vm data.Registers set from storage luamc:vm data.Temp.StackFrame.OldRegisters
data modify storage luamc:vm data.Constants set from storage luamc:vm data.Temp.StackFrame.OldConstants
data modify storage luamc:vm data.CurrentProtoID set from storage luamc:vm data.Temp.StackFrame.OldProtoID

# 5. Restore the program counter and set the jump flag
execute store result score #luamc luamc_pc run data get storage luamc:vm data.Temp.StackFrame.return_pc
scoreboard players set #luamc luamc.flags 1
