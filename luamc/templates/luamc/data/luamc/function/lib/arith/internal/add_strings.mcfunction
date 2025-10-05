# Prepares arguments and calls the string concatenation macro.
# Input: luamc:vm data.Temp.Arith.A.value and B.value
# Output: luamc:vm data.Temp.Arith.Result

# 1. Prepare arguments for the macro
data modify storage luamc:vm data.Temp.MacroArgs set value {}
data modify storage luamc:vm data.Temp.MacroArgs.str1 set from storage luamc:vm data.Temp.Arith.A.value
data modify storage luamc:vm data.Temp.MacroArgs.str2 set from storage luamc:vm data.Temp.Arith.B.value

# 2. Call the macro
function luamc:lib/string/concat with storage luamc:vm data.Temp.MacroArgs