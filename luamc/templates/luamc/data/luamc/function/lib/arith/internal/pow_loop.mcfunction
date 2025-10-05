# --- Power Operation Loop Body (Recursive) ---

# 1. Multiply the current result by the base.
#    Result = (Result * scale)
#    Base   = (Base_val * scale)
#    (Result * scale) * (Base_val * scale) = (Result * Base_val * scale * scale)
#    We MUST divide by the scale to correct this.
scoreboard players operation #luamc luamc.calc.Result *= #luamc luamc.calc.A
scoreboard players operation #luamc luamc.calc.Result /= #FLOAT_SCALE luamc.const

# 2. Decrement the loop counter.
scoreboard players remove #luamc luamc.loop.counter 1

# 3. Recurse if the counter is still greater than 0.
execute if score #luamc luamc.loop.counter matches 1.. run function luamc:lib/arith/internal/pow_loop