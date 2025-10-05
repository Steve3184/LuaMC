# Implements the 'print' builtin.
# Reads its first argument from luamc:vm data.Temp.Args[0]

# TODO: Add logic to handle multiple arguments and format them.
# For now, just prints the first argument's value.
tellraw @a ["",{"text":"[LuaVM] ","color":"green"},{"nbt":"data.Temp.Args[0].value","storage":"luamc:vm"}]