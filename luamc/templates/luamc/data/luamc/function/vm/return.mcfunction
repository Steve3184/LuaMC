# --- Return Dispatcher (v3) ---
# This function ONLY decides where to go next.

# If the call stack IS empty, we are returning from the main function.
execute unless data storage luamc:vm data.CallStack[0] run function luamc:builtins/internal/end_program

# If the call stack is NOT empty, we are returning from a closure.
execute if data storage luamc:vm data.CallStack[0] run function luamc:vm/internal/return_from_closure
