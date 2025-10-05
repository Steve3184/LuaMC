# =================================================================
#                 Power Operation (pow) - x^y
# =================================================================
# Implements integer exponentiation by repeated multiplication.
# NOTE: This implementation does not handle negative or fractional exponents.
#
# @input luamc:vm data.Temp.Arith.A  - The base (x).
# @input luamc:vm data.Temp.Arith.B  - The exponent (y).
# @output luamc:vm data.Temp.Arith.Result - The result of x^y.
# =================================================================

# 1. Load base (x) and exponent (y) into scoreboards.
#    Since both are scaled by FLOAT_SCALE, we need to un-scale the exponent.
execute store result score #luamc luamc.calc.A run data get storage luamc:vm data.Temp.Arith.A.value
execute store result score #luamc luamc.loop.counter run data get storage luamc:vm data.Temp.Arith.B.value
scoreboard players operation #luamc luamc.loop.counter /= #FLOAT_SCALE luamc.const

# 2. Initialize the result accumulator.
#    The starting value for multiplication is 1. We must scale it to match our number format.
scoreboard players operation #luamc luamc.calc.Result = #FLOAT_SCALE luamc.const

# 3. Handle edge case: y = 0. The result is 1.
#    If the counter is 0 or less, the loop won't run, and the result will be 1 (scaled), which is correct.
#    Let's also handle y < 0 by treating it as y=0 for now. The result will be 1.

# 4. Start the multiplication loop if exponent > 0
execute if score #luamc luamc.loop.counter matches 1.. run function luamc:lib/arith/internal/pow_loop

# 5. Store the final result from the accumulator.
#    The accumulator is already correctly scaled.
data modify storage luamc:vm data.Temp.Arith.Result set value {type:"number", value:0}
execute store result storage luamc:vm data.Temp.Arith.Result.value int 1.0 run scoreboard players get #luamc luamc.calc.Result