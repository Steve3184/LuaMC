# --- Implements the NOT operation ---
# Expects input in Temp.Operand
# Places the result in Temp.Result

# Rule: The result of 'not' is TRUE if the operand is 'nil' or 'false',
#       and FALSE for everything else.

# 1. Default the result to false. This covers all "truthy" values.
data modify storage luamc:vm data.Temp.Result set value {type:"boolean", value:0b}

# 2. Check for the two specific "falsy" conditions and set the result to true if they match.
# Condition a: operand is nil
execute if data storage luamc:vm {data:{Temp:{Operand:{type:"nil"}}}} run data modify storage luamc:vm data.Temp.Result set value {type:"boolean", value:1b}

# Condition b: operand is the boolean 'false'
execute if data storage luamc:vm {data:{Temp:{Operand:{type:"boolean", value:0b}}}} run data modify storage luamc:vm data.Temp.Result set value {type:"boolean", value:1b}