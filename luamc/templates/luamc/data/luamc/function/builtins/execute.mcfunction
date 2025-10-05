# Implements the 'execute' builtin (glue function).
# Reads the command from luamc:vm data.Temp.Args[0].value

# 1. Copy the command string to the macro arguments
data modify storage luamc:vm data.Temp.MacroArgs.cmd set from storage luamc:vm data.Temp.Args[0].value
# 2. Call the macro with the command string
function luamc:builtins/internal/macro_execute with storage luamc:vm data.Temp.MacroArgs