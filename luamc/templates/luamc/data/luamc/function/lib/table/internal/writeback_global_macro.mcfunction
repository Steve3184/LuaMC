# --- Macro to write a table back to the Globals object ---
# Expected input (via `with storage`): {MacroArgs:{varname:"..."}}
# Reads the table data from Temp.TableOp.Table

$data modify storage luamc:vm data.Globals.$(varname) set from storage luamc:vm data.Temp.TableOp.Table