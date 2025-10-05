# --- Prepares and calls the string equality macro ---

# 1. Prepare arguments for the macro. We need to compare A.value against B.value.
#    The macro will substitute B's value into the command.
data modify storage luamc:vm data.Temp.MacroArgs.str_to_compare set from storage luamc:vm data.Temp.Arith.B.value

# 2. Call the macro
function luamc:lib/comp/internal/macro_eq_strings with storage luamc:vm data.Temp.MacroArgs