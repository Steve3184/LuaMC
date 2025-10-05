# --- Macro to copy a single return value (v2) ---
# Expected input (via `with storage`): {MacroArgs:{start_reg:S, result_reg_base:D}}

# Step 1: Copy from the current register frame to a temporary location.
# [FIX] The path to the macro variables is via MacroArgs.
$data modify storage luamc:vm data.Temp.ReturnValue set from storage luamc:vm data.Registers[$(start_reg)]

# Step 2: Copy from the temp location to the OLD register frame.
$data modify storage luamc:vm data.Temp.StackFrame.OldRegisters[$(result_reg_base)] set from storage luamc:vm data.Temp.ReturnValue