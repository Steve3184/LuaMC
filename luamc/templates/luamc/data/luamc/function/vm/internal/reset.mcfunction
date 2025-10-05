# --- LuaMC VM Reset ---

# 1. Setup scoreboards
scoreboard objectives add luamc_pc dummy
scoreboard objectives add luamc_sub_pc dummy
scoreboard objectives add luamc.flags dummy
scoreboard objectives add luamc.func_id dummy
scoreboard objectives add luamc.func_reg dummy
scoreboard objectives add luamc.calc.A dummy
scoreboard objectives add luamc.calc.B dummy
scoreboard objectives add luamc.const dummy
scoreboard objectives add luamc.flags.cond_result dummy
scoreboard objectives add luamc.loop.jmp_target dummy
scoreboard objectives add luamc.loop.step dummy
scoreboard objectives add luamc.Temp.num_params dummy
scoreboard objectives add luamc.Temp.num_returns dummy
scoreboard objectives add luamc.Temp.return_pc dummy
scoreboard objectives add luamc.Temp.C_val dummy
scoreboard objectives add luamc.loop.index dummy
scoreboard objectives add luamc.loop.table_size dummy
scoreboard objectives add luamc.flags.found_key dummy
scoreboard objectives add luamc.loop.counter dummy
scoreboard objectives add luamc.calc.Result dummy
# 2. Initialize VM state
scoreboard players set #luamc luamc_pc 0
data modify storage luamc:vm data set value {CurrentProtoID:"main", Constants: [], Registers: [], Globals: {}, CallStack: [], Temp: {Callable: {}, Args: [], Operand: {}, Arith: {}, MacroArgs: {}, ForLoop: {}, GlobalOpValue: {}, CallInfo: {}, ReturnInfo: {}, ReturnValue: {}, ConcatResult: {}, TestArgs: {}, Result: {}, TableOp: {}, LenOp: {}}}

# 3. Setup the initial environment for the main function
# This will load constants and initialize registers for the main chunk.
function luamc:prototypes/main/setup_frame

# 4. Run one-time setup
function luamc:internal_setup