# --- 'Equal' Type Dispatcher ---
# Expects operands in luamc:vm data.Temp.Arith.A and B
# Sets luamc.flags.cond_result to 1 (true) or 0 (false)

# Default to false
scoreboard players set #luamc luamc.flags.cond_result 0

# If both are numbers, call number comparison
execute if data storage luamc:vm {data:{Temp:{Arith:{A:{type:"number"}, B:{type:"number"}}}}} run function luamc:lib/comp/internal/eq_numbers

# If both are strings, call string comparison
execute if data storage luamc:vm {data:{Temp:{Arith:{A:{type:"string"}, B:{type:"string"}}}}} run function luamc:lib/comp/internal/eq_strings