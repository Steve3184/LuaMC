# Implements the ADD operation.
# Expects operands in luamc:vm data.Temp.Arith.A and data.Temp.Arith.B
# Places result in luamc:vm data.Temp.Arith.Result

# Default result to nil in case of type error
data modify storage luamc:vm data.Temp.Arith.Result set value {type:"nil", value:0}

# TYPE DISPATCHER
# If both are numbers, call number addition
execute if data storage luamc:vm {data:{Temp:{Arith:{A:{type:"number"}, B:{type:"number"}}}}} run function luamc:lib/arith/internal/add_numbers

# If both are strings, call string concatenation
execute if data storage luamc:vm {data:{Temp:{Arith:{A:{type:"string"}, B:{type:"string"}}}}} run function luamc:lib/arith/internal/add_strings

# If both are numbers, call number addition
execute if data storage luamc:vm {data:{Temp:{Arith:{A:{type:"number"}, B:{type:"string"}}}}} run function luamc:lib/arith/internal/add_strings

# If both are strings, call string concatenation
execute if data storage luamc:vm {data:{Temp:{Arith:{A:{type:"string"}, B:{type:"number"}}}}} run function luamc:lib/arith/internal/add_strings

# TODO: Add logic for string-to-number coercion