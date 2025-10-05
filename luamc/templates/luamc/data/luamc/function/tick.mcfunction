# --- LuaMC VM Tick ---

# Reset jump flag for this tick
scoreboard players set #luamc luamc.flags 0

# 2. Call the central dispatcher to execute the currently active function.
# It will handle all PC range checks internally.
function luamc:vm/execute_active_proto