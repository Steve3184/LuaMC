# --- Implements FORPREP logic (v2) ---
# This function ONLY calculates Index = Index - Step.
# It does NOT jump.

# 1. Load values
execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.ForLoop.Index.value
execute store result score #luamc luamc.calc.B run data get storage luamc:vm data.Temp.ForLoop.Step.value

# 2. Calculate
scoreboard players operation #luamc luamc.calc.A -= #luamc luamc.calc.B

# 3. Store result back to Temp storage
execute store result storage luamc:vm data.Temp.ForLoop.Index.value int 1 run scoreboard players get #luamc luamc.calc.A