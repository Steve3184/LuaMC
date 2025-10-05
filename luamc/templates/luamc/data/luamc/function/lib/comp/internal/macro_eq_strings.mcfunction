# --- Macro for string equality check ---
# Expected input (via `with storage`): {str_to_compare:"..."}
# It checks if data.Temp.Arith.A.value is equal to the provided string.

$execute if data storage luamc:vm {data:{Temp:{Arith:{A:{value:"$(str_to_compare)"}}}}} run scoreboard players set #luamc luamc.flags.cond_result 1