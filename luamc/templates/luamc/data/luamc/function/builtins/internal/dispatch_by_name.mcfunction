# Dispatches to specific builtin functions based on the 'name' field.

execute if data storage luamc:vm {data:{Temp:{Callable:{name:"print"}}}} run function luamc:builtins/print
execute if data storage luamc:vm {data:{Temp:{Callable:{name:"execute"}}}} run function luamc:builtins/execute