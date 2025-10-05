# --- Implements FORLOOP logic (v2) ---
# This function ONLY calculates and decides. It does NOT jump.
# It sets luamc.flags.cond_result to 1 if the loop continues, 0 otherwise.

# 1. Update Index = Index + Step
execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.ForLoop.Index.value
execute store result score #luamc luamc.calc.B run data get storage luamc:vm data.Temp.ForLoop.Step.value
scoreboard players operation #luamc luamc.calc.A += #luamc luamc.calc.B
execute store result storage luamc:vm data.Temp.ForLoop.Index.value int 1 run scoreboard players get #luamc luamc.calc.A

# 2. Load other variables for the check
execute store result score #luamc luamc.calc.B run data get storage luamc:vm data.Temp.ForLoop.Limit.value
execute store result score #luamc luamc.loop.step run data get storage luamc:vm data.Temp.ForLoop.Step.value

# 3. Perform the check and set the result flag
# Default to false (don't continue)
scoreboard players set #luamc luamc.flags.cond_result 0
# If step is positive, check Index <= Limit
execute if score #luamc luamc.loop.step matches 1.. if score #luamc luamc.calc.A <= #luamc luamc.calc.B run scoreboard players set #luamc luamc.flags.cond_result 1
# If step is negative, check Index >= Limit
execute if score #luamc luamc.loop.step matches ..-1 if score #luamc luamc.calc.A >= #luamc luamc.calc.B run scoreboard players set #luamc luamc.flags.cond_result 1