# --- Implements the LEN (#) operation ---
# Expects input in Temp.LenOp: {Operand:{...}, DestReg:...}

# 1. Default the result to a nil value.
data modify storage luamc:vm data.Temp.MacroArgs.dest_reg set from storage luamc:vm data.Temp.LenOp.DestReg
function luamc:lib/table/internal/set_dest_reg_nil with storage luamc:vm data.Temp

# 2. Dispatch based on the operand type.
execute if data storage luamc:vm {data:{Temp:{LenOp:{Operand:{type:"string"}}}}} run function luamc:lib/op/internal/len_string
execute if data storage luamc:vm {data:{Temp:{LenOp:{Operand:{type:"table"}}}}} run function luamc:lib/op/internal/len_table