# ...
# Check if the called object is a builtin function
execute if data storage luamc:vm {data:{Temp:{Callable:{type:"builtin"}}}} run function luamc:builtins/internal/dispatch_by_name

# [新增] Check if the called object is a Lua closure
execute if data storage luamc:vm {data:{Temp:{Callable:{type:"closure"}}}} run function luamc:builtins/call_closure