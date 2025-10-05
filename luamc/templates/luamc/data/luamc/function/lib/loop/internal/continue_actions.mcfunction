# --- Actions to perform when a FORLOOP continues ---
# This function is only called if the condition was met.

# 1. Copy updated Index to the User Variable in Temp storage
data modify storage luamc:vm data.Temp.ForLoop.UserVar set from storage luamc:vm data.Temp.ForLoop.Index

# 2. Write back Index and UserVar from Temp to the main Registers
#    We need a macro to do this flexibly based on the base register A.
#    For now, we'll use a helper scoreboard.
execute store result storage luamc:vm data.Temp.base_reg int 1.0 run scoreboard players get #luamc luamc.loop.base_reg
# This part is still tricky without macros. A better approach is needed.
# Let's use macros.

# (The handler will be updated to use this macro)
# Expected input (via `with storage`): {base_reg: A}
function luamc:lib/loop/internal/continue_actions_helper with storage luamc:vm data.Temp
# This requires calculating A+3. Let's simplify and do it directly.

# Simplified version for now (less flexible, but demonstrates the principle)
# Assume base_reg is on scoreboard luamc.loop.base_reg
# We'd need a macro for Registers[$(base_reg)+3] which is not possible.
# Let's rethink.