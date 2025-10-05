# Expects {MacroArgs:{dest_reg:...}}
$data modify storage luamc:vm data.Registers[$(dest_reg)] set value {type:"nil", value:0}