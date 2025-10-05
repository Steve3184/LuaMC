# --- Implements the TESTSET operation (v2) ---
# Logic: if (bool(Operand) == C) then R(A) := R(B) else pc++

# 1. Evaluate the "truthiness" of the operand R(B).
scoreboard players set #luamc luamc.flags.cond_result 1
execute if data storage luamc:vm {data:{Temp:{TestArgs:{Operand:{type:"nil"}}}}} run scoreboard players set #luamc luamc.flags.cond_result 0
execute if data storage luamc:vm {data:{Temp:{TestArgs:{Operand:{type:"boolean", value:0b}}}}} run scoreboard players set #luamc luamc.flags.cond_result 0

# 2. Get the C parameter's value from NBT into a scoreboard.
execute store result score #luamc luamc.Temp.C_val run data get storage luamc:vm data.Temp.TestArgs.C

# 3. Apply the C flag logic.
#    "if truthiness MATCHES C's expectation, then SET, otherwise JUMP"

# --- SET Actions (when they match) ---
# Case 1: C is 0 (expects false), and the result was 0 (false). They match, so SET.
execute if score #luamc luamc.Temp.C_val matches 0 if score #luamc luamc.flags.cond_result matches 0 run function luamc:lib/bool/internal/testset_do_set
# Case 2: C is not 0 (expects true), and the result was 1 (true). They match, so SET.
execute if score #luamc luamc.Temp.C_val matches 1.. if score #luamc luamc.flags.cond_result matches 1 run function luamc:lib/bool/internal/testset_do_set

# --- JUMP Actions (when they do NOT match) ---
# Case 3: C is 0 (expects false), but the result was 1 (true). They don't match, so JUMP.
execute if score #luamc luamc.Temp.C_val matches 0 if score #luamc luamc.flags.cond_result matches 1 run scoreboard players add #luamc luamc_pc 1
# Case 4: C is not 0 (expects true), but the result was 0 (false). They don't match, so JUMP.
execute if score #luamc luamc.Temp.C_val matches 1.. if score #luamc luamc.flags.cond_result matches 0 run scoreboard players add #luamc luamc_pc 1