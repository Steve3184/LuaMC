# Macro for concatenating two strings.
# Expected input (via `with storage`): {str1:"...", str2:"..."}
# Places result in luamc:vm data.Temp.Arith.Result

$data modify storage luamc:vm data.Temp.Arith.Result set value {type:"string", value:"$(str1)$(str2)"}