$execute store success score #luamc luamc.flags.found_key run data modify storage luamc:vm data.Temp.Arith.A set from storage luamc:vm data.Temp.TableOp.Table.value[$(key)]
$execute if score #luamc luamc.flags.found_key matches 1 run data modify storage luamc:vm data.Temp.TableOp.Table.value[$(key)].v set from storage luamc:vm data.Temp.TableOp.Value
$execute if score #luamc luamc.flags.found_key matches 0 run data modify storage luamc:vm data.Temp.TableOp.Table.value append value $(key)
execute if score #luamc luamc.flags.found_key matches 0 run data modify storage luamc:vm data.Temp.TableOp.Table.value[-1].v set from storage luamc:vm data.Temp.TableOp.Value
$data modify storage luamc:vm data.Registers[$(dest_reg)] set from storage luamc:vm data.Temp.TableOp.Table