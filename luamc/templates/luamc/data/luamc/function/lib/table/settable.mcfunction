# --- Implements SETTABLE ---
# Expects input in Temp.TableOp: {Table:{...}, Key:{...}, Value:{...}, TableReg:...}

# 1. Initialize loop variables
scoreboard players set #luamc luamc.flags.found_key 0
execute store result score #luamc luamc.loop.table_size run data get storage luamc:vm data.Temp.TableOp.Table.value
data modify storage luamc:vm data.Temp.MacroArgs.key set from storage luamc:vm data.Temp.TableOp.Key

# 2. Start the loop if the table is not empty
data modify storage luamc:vm data.Temp.MacroArgs.dest_reg set from storage luamc:vm data.Temp.TableOp.TableReg
data modify storage luamc:vm data.Temp.Arith.A set value {}
function luamc:lib/table/internal/set_key with storage luamc:vm data.Temp.MacroArgs

# 4. Write the (potentially modified) table back to its original register
execute store success score #luamc luamc.flags.cond_result run data get storage luamc:vm data.Temp.TableOp.Table.__globalName
execute if score #luamc luamc.flags.cond_result matches 1 run function luamc:lib/table/internal/writeback_global
