# Implements the 'Less Than' operation.
# Expects operands in luamc:vm data.Temp.Arith.A and data.Temp.Arith.B
# Places boolean result (1 or 0) in scoreboard luamc.flags.cond_result

# 1. Load operand values into scoreboards
execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.Arith.A.value
execute store result score #luamc luamc.calc.B run data get storage luamc:vm data.Temp.Arith.B.value

# 2. Perform comparison and store result
# Default to false (0)
scoreboard players set #luamc luamc.flags.cond_result 0
# If A < B, set to true (1)
execute if score #luamc luamc.calc.A < #luamc luamc.calc.B run scoreboard players set #luamc luamc.flags.cond_result 1