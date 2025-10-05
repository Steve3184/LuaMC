# --- Implements the TEST operation (v2) ---
# Logic: if (bool(Operand) != C) then pc++

# 1. Evaluate the "truthiness" of the operand.
#    Result in luamc.flags.cond_result: 1 for true, 0 for false.
scoreboard players set #luamc luamc.flags.cond_result 1
execute if data storage luamc:vm {data:{Temp:{TestArgs:{Operand:{type:"nil"}}}}} run scoreboard players set #luamc luamc.flags.cond_result 0
execute if data storage luamc:vm {data:{Temp:{TestArgs:{Operand:{type:"boolean", value:0b}}}}} run scoreboard players set #luamc luamc.flags.cond_result 0

# 2. Get the C parameter's value from NBT into a scoreboard.
execute store result score #luamc luamc.Temp.C_val run data get storage luamc:vm data.Temp.TestArgs.C

# 3. Apply the C flag logic to decide whether to jump.
#    Jump if the truthiness (cond_result) is NOT equal to C's expectation.
#    C's expectation: C=0 means false (0), C!=0 means true (1).

# Case 1: C is 0 (expects false), but the result was 1 (true). They are not equal, so JUMP.
execute if score #luamc luamc.Temp.C_val matches 0 if score #luamc luamc.flags.cond_result matches 1 run scoreboard players add #luamc luamc_pc 2

# Case 2: C is not 0 (expects true), but the result was 0 (false). They are not equal, so JUMP.
execute if score #luamc luamc.Temp.C_val matches 1.. if score #luamc luamc.flags.cond_result matches 0 run scoreboard players add #luamc luamc_pc 2