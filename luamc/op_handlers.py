from .instruction import Instruction

STORAGE = "luamc:vm"
VIRTUAL_PLAYER = "#luamc"
ROOT_PATH = "data"
FLOAT_SCALE = 1

BUILTIN_NAMES = {"print", "execute"}

def _get_rk_operand_to_storage(inst: Instruction, arg_letter: str, storage_path: str) -> list[str]:
    arg_val = getattr(inst, arg_letter)
    is_const = (arg_val & 0x100) != 0
    idx = arg_val & 0xFF
    
    source_path = f"Constants[{idx}]" if is_const else f"Registers[{idx}]"
    
    return [f"data modify storage {STORAGE} {storage_path} set from storage {STORAGE} {ROOT_PATH}.{source_path}"]

def handle_loadk(inst: Instruction) -> list[str]:
    return [f"data modify storage {STORAGE} {ROOT_PATH}.Registers[{inst.a}] set from storage {STORAGE} {ROOT_PATH}.Constants[{inst.bx}]"]

def handle_move(inst: Instruction) -> list[str]:
    return [f"data modify storage {STORAGE} {ROOT_PATH}.Registers[{inst.a}] set from storage {STORAGE} {ROOT_PATH}.Registers[{inst.b}]"]
def handle_setglobal(inst: Instruction) -> list[str]:
    var_name = inst.extra['constants'][inst.bx]
    source_reg = inst.a

    commands = [
        f'# SETGLOBAL "{var_name}" := R({source_reg})',
        "# 1. Prepare arguments for the macro",
        f'data modify storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs set value {{}}',
        f'data modify storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs.varname set value "{var_name}"',
        f'data modify storage {STORAGE} {ROOT_PATH}.Temp.GlobalOpValue set from storage {STORAGE} {ROOT_PATH}.Registers[{source_reg}]',
        
        f'execute if data storage {STORAGE} {{data:{{Temp:{{GlobalOpValue:{{type:"table"}}}}}}}} run data modify storage {STORAGE} {ROOT_PATH}.Temp.GlobalOpValue.__globalName set value "{var_name}"',
        f'execute if data storage {STORAGE} {{data:{{Temp:{{GlobalOpValue:{{type:"table"}}}}}}}} run data modify storage {STORAGE} {ROOT_PATH}.Registers[{source_reg}].__globalName set value "{var_name}"',
        f'# 2. Call the macro to perform the dynamic set operation',
        f"function {STORAGE.split(':')[0]}:lib/global/setglobal with storage {STORAGE} data.Temp.MacroArgs"
    ]
    return commands

def handle_getglobal(inst: Instruction) -> list[str]:
    dest_reg = inst.a
    var_name = inst.extra['constants'][inst.bx]

    if var_name in BUILTIN_NAMES:
        return [f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{dest_reg}] set value {{type:"builtin", name:"{var_name}"}}']
    
    else:
        commands = [
            f'# GETGLOBAL R({dest_reg}) := "{var_name}"',
            "# 1. Prepare arguments for the macro",
            f'data modify storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs set value {{}}',
            f'data modify storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs.varname set value "{var_name}"',
            f'data modify storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs.dest_reg set value {dest_reg}',

            f'# 2. Call the macro to perform the dynamic get operation',
            f"function {STORAGE.split(':')[0]}:lib/global/getglobal with storage {STORAGE} data.Temp.MacroArgs"
        ]
        return commands

def _generate_binary_arithmetic(inst: Instruction, op_name: str) -> list[str]:
    reg_a = inst.a
    commands = [
        f"# {inst.op_name} R({reg_a}) via luamc:lib/arith/{op_name}",
        "# 1. Prepare operands in Temp storage",
    ]
    commands.extend(_get_rk_operand_to_storage(inst, 'b', f"{ROOT_PATH}.Temp.Arith.A"))
    commands.extend(_get_rk_operand_to_storage(inst, 'c', f"{ROOT_PATH}.Temp.Arith.B"))

    commands.append(f"# 2. Call the library function")
    commands.append(f"function {STORAGE.split(':')[0]}:lib/arith/{op_name}")
    
    commands.append(f"# 3. Store result from Temp into R({reg_a})")
    commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Registers[{reg_a}] set from storage {STORAGE} {ROOT_PATH}.Temp.Arith.Result")
    
    return commands

def handle_unm(inst: Instruction) -> list[str]:
    """处理 UNM (unary minus): R(A) := -R(B)"""
    return [
        f"# UNM R({inst.a}) := -R({inst.b})",
        f"execute store result score {VIRTUAL_PLAYER} luamc.calc.A run data get storage {STORAGE} {ROOT_PATH}.Registers[{inst.b}].value",
        f"scoreboard players operation {VIRTUAL_PLAYER} luamc.calc.A *= #-1 luamc.const",
        f"execute store result storage {STORAGE} {ROOT_PATH}.Registers[{inst.a}].value int 1.0 run scoreboard players get {VIRTUAL_PLAYER} luamc.calc.A",
        f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{inst.a}].type set value "number"'
    ]

def handle_not(inst: Instruction) -> list[str]:
    return [
        f"# NOT R({inst.a}) := not R({inst.b})",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.Operand set from storage {STORAGE} {ROOT_PATH}.Registers[{inst.b}]",
        f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{inst.a}] set value {{type:"boolean", value:0b}}',
        f'execute if data storage {STORAGE} {{{ROOT_PATH}.Temp.Operand.type="nil"}} run data modify storage {STORAGE} {ROOT_PATH}.Registers[{inst.a}].value set value 1b',
        f'execute if data storage {STORAGE} {{{ROOT_PATH}.Temp.Operand.value=0b, {ROOT_PATH}.Temp.Operand.type="boolean"}} run data modify storage {STORAGE} {ROOT_PATH}.Registers[{inst.a}].value set value 1b',
    ]

def _generate_comparison(inst: Instruction, op: str, jump_condition: str) -> list[str]:
    commands = [f"# {inst.op_name} if (RK({inst.b}) {op} RK({inst.c})) ~= {inst.a} then pc++"]
    commands.extend(_get_rk_operand_to_scoreboard(inst, 'b', 'luamc.calc.A'))
    commands.extend(_get_rk_operand_to_scoreboard(inst, 'c', 'luamc.calc.B'))
    jump_prefix = "execute if" if inst.a == 1 else "execute unless"

    commands.append(f"{jump_prefix} score {VIRTUAL_PLAYER} luamc.calc.A {jump_condition} {VIRTUAL_PLAYER} luamc.calc.B run scoreboard players add {VIRTUAL_PLAYER} luamc_pc 1")
    return commands

def handle_call(inst: Instruction) -> list[str]:
    func_reg, num_params, num_results = inst.a, (inst.b - 1), (inst.c - 1)
    
    commands = [
        f"# CALL R({func_reg}), {num_params} params, {num_results} results",
        "# 1. Store call info for the dispatcher",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.Callable set from storage {STORAGE} {ROOT_PATH}.Registers[{func_reg}]",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.CallInfo set value {{result_reg_base:{func_reg}, num_results:{num_results}, num_params:{num_params}}}",
        
        "# 2. Prepare arguments",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.Args set value []",
    ]
    if inst.b != 0:
        for i in range(num_params):
            commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Temp.Args append from storage {STORAGE} {ROOT_PATH}.Registers[{func_reg + 1 + i}]")
    
    commands.append("# 3. Dispatch to the appropriate handler")
    commands.append(f"function {STORAGE.split(':')[0]}:builtins/dispatcher")
    return commands

def handle_return(inst: Instruction) -> list[str]:
    start_reg = inst.a
    num_returns = inst.b - 1
    
    commands = [
        f"# RETURN {num_returns} values from R({start_reg})",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ReturnInfo set value {{start_reg:{start_reg}, num_returns:{num_returns}}}",
        f"function {STORAGE.split(':')[0]}:vm/return"
    ]
    return commands

def handle_jmp(inst: Instruction) -> list[str]:
    target_pc = inst.line + 1 + inst.sbx
    return [
        f"scoreboard players set {VIRTUAL_PLAYER} luamc.flags 1",
        f"scoreboard players set {VIRTUAL_PLAYER} luamc_pc {target_pc}"
    ]

def _generate_comparison_op(inst: Instruction, op_name: str) -> list[str]:
    commands = [
        f"# {inst.op_name} (A={inst.a}), comparing RK({inst.b}) and RK({inst.c})",
        "# 1. Prepare operands for the library function",
    ]
    commands.extend(_get_rk_operand_to_storage(inst, 'b', f"{ROOT_PATH}.Temp.Arith.A"))
    commands.extend(_get_rk_operand_to_storage(inst, 'c', f"{ROOT_PATH}.Temp.Arith.B"))

    commands.append(f"# 2. Call the library function for '{op_name}'")
    commands.append(f"function {STORAGE.split(':')[0]}:lib/comp/{op_name}")
    
    commands.append(f"# 3. Skip next instruction (the JMP) if condition is met")
    if inst.a == 0:
        commands.append(f"execute if score {VIRTUAL_PLAYER} luamc.flags.cond_result matches 1 run scoreboard players add {VIRTUAL_PLAYER} luamc_pc 2")
    else:
        commands.append(f"execute if score {VIRTUAL_PLAYER} luamc.flags.cond_result matches 0 run scoreboard players add {VIRTUAL_PLAYER} luamc_pc 2")

    return commands

def handle_forprep(inst: Instruction) -> list[str]:
    reg_a = inst.a
    target_pc = inst.line + 1 + inst.sbx
    
    commands = [
        f"# FORPREP R({reg_a}), jumping to {target_pc}",
        "# 1. Prepare loop variables for the library function",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ForLoop set value {{}}",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Index set from storage {STORAGE} {ROOT_PATH}.Registers[{reg_a}]",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Step set from storage {STORAGE} {ROOT_PATH}.Registers[{reg_a + 2}]",
        
        "# 2. Call the library function to perform the initial calculation (Index -= Step).",
        f"function {STORAGE.split(':')[0]}:lib/loop/forprep",

        "# 3. Write back the modified index from Temp storage.",
        f"data modify storage {STORAGE} {ROOT_PATH}.Registers[{reg_a}] set from storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Index",
        
        "# 4. Perform the jump to the FORLOOP instruction.",
        f"scoreboard players set {VIRTUAL_PLAYER} luamc.flags 1",
        f"scoreboard players set {VIRTUAL_PLAYER} luamc_pc {target_pc}",
    ]
    return commands

def handle_forloop(inst: Instruction) -> list[str]:
    reg_a = inst.a
    target_pc = inst.line + 1 + inst.sbx

    commands = [
        f"# FORLOOP R({reg_a}), potentially jumping back to {target_pc}",
        "# 1. Prepare loop variables for the library function",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ForLoop set value {{}}",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Index set from storage {STORAGE} {ROOT_PATH}.Registers[{reg_a}]",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Limit set from storage {STORAGE} {ROOT_PATH}.Registers[{reg_a + 1}]",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Step set from storage {STORAGE} {ROOT_PATH}.Registers[{reg_a + 2}]",
        
        "# 2. Call the library function to decide if loop continues (sets luamc.flags.cond_result)",
        f"function {STORAGE.split(':')[0]}:lib/loop/forloop",

        "# 3. If loop continues (cond_result=1), perform all required actions",
        f'execute if score {VIRTUAL_PLAYER} luamc.flags.cond_result matches 1 run data modify storage {STORAGE} {ROOT_PATH}.Registers[{reg_a}] set from storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Index',
        f'execute if score {VIRTUAL_PLAYER} luamc.flags.cond_result matches 1 run data modify storage {STORAGE} {ROOT_PATH}.Registers[{reg_a + 3}] set from storage {STORAGE} {ROOT_PATH}.Temp.ForLoop.Index',
        f'execute if score {VIRTUAL_PLAYER} luamc.flags.cond_result matches 1 run scoreboard players set {VIRTUAL_PLAYER} luamc_pc {target_pc}',
        f'execute if score {VIRTUAL_PLAYER} luamc.flags.cond_result matches 1 run scoreboard players set {VIRTUAL_PLAYER} luamc.flags 1',
    ]
    return commands

def handle_closure(inst: Instruction) -> list[str]:
    dest_reg = inst.a
    proto_index = inst.bx
    current_proto_id = inst.extra['proto_id']
    
    child_proto_id = f"{current_proto_id}_{proto_index}"

    return [
        f"# CLOSURE R({dest_reg}) := prototype {child_proto_id}",
        f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{dest_reg}] set value {{type:"closure", proto_id:"{child_proto_id}"}}'
    ]
def handle_concat(inst: Instruction) -> list[str]:
    dest_reg = inst.a
    start_reg = inst.b
    end_reg = inst.c
    
    namespace = STORAGE.split(':')[0]

    commands = [
        f"# CONCAT R({dest_reg}) := R({start_reg})..R({end_reg})",
    ]

    commands.append("# 1. Initialize the accumulator with the first value")
    commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ConcatResult set from storage {STORAGE} {ROOT_PATH}.Registers[{start_reg}]")

    if start_reg < end_reg:
        commands.append("# 2. Iteratively append the remaining values")
        for i in range(start_reg + 1, end_reg + 1):
            commands.append(f"# -- Appending R({i}) --")
            commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs.str1 set from storage {STORAGE} {ROOT_PATH}.Temp.ConcatResult.value")
            commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs.str2 set from storage {STORAGE} {ROOT_PATH}.Registers[{i}].value")
            commands.append(f"function {namespace}:lib/string/concat with storage {STORAGE} {ROOT_PATH}.Temp.MacroArgs")
            commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Temp.ConcatResult set from storage {STORAGE} {ROOT_PATH}.Temp.Arith.Result")

    commands.append("# 3. Store the final result in the destination register")
    commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Registers[{dest_reg}] set from storage {STORAGE} {ROOT_PATH}.Temp.ConcatResult")

    return commands

def handle_loadbool(inst: Instruction) -> list[str]:
    dest_reg = inst.a
    value = inst.b
    skip = inst.c

    commands = [
        f'# LOADBOOL R({dest_reg}) := {"true" if value == 1 else "false"}',
        f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{dest_reg}] set value {{type:"boolean", value:{value}b}}'
    ]
    if skip != 0:
        commands.append(f'# and skip next instruction')
        commands.append(f"scoreboard players add {VIRTUAL_PLAYER} luamc_pc 2")
    
    return commands

def _generate_test_op(inst: Instruction, op_name: str) -> list[str]:
    reg_a = inst.a
    reg_b = inst.b
    flag_c = inst.c
    
    namespace = STORAGE.split(':')[0]
    
    commands = [
        f"# {inst.op_name} A={reg_a}, B={reg_b}, C={flag_c}",
        "# 1. Prepare arguments for the library function",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TestArgs set value {{}}",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TestArgs.Operand set from storage {STORAGE} {ROOT_PATH}.Registers[{reg_b if op_name == 'testset' else reg_a}]",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TestArgs.A set value {reg_a}",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TestArgs.B set value {reg_b}",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TestArgs.C set value {flag_c}",

        f"# 2. Call the library function",
        f"function {namespace}:lib/bool/{op_name}"
    ]
    return commands
def handle_loadnil(inst: Instruction) -> list[str]:
    start_reg = inst.a
    end_reg = inst.b
    
    commands = [
        f"# LOADNIL R({start_reg})..R({end_reg})",
    ]

    for i in range(start_reg, end_reg + 1):
        commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Registers[{i}] set value {{type:\"nil\", value:0}}")

    return commands

def handle_not(inst: Instruction) -> list[str]:
    dest_reg = inst.a
    source_reg = inst.b
    
    namespace = STORAGE.split(':')[0]

    commands = [
        f"# NOT R({dest_reg}) := not R({source_reg})",
        "# 1. Prepare operand for the library function",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.Operand set from storage {STORAGE} {ROOT_PATH}.Registers[{source_reg}]",
        
        "# 2. Call the library function to perform the logic",
        f"function {namespace}:lib/bool/not",
        
        "# 3. Store the result from the temporary location into the destination register",
        f"data modify storage {STORAGE} {ROOT_PATH}.Registers[{dest_reg}] set from storage {STORAGE} {ROOT_PATH}.Temp.Result"
    ]
    return commands

def handle_newtable(inst: Instruction) -> list[str]:
    dest_reg = inst.a
    # B and C are ignored
    return [
        f'# NEWTABLE R({dest_reg}) := {{}}',
        f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{dest_reg}] set value {{type:"table", value:[]}}'
    ]

def _prepare_table_op(inst: Instruction, op_name: str) -> list[str]:
    namespace = STORAGE.split(':')[0]
    if op_name == 'gettable':
        table_reg, key_arg, val_arg, dest_reg = inst.b, inst.c, None, inst.a
        base_cmd = f"# GETTABLE R({dest_reg}) := R({table_reg})[RK({key_arg})]"
    else: # settable
        table_reg, key_arg, val_arg, dest_reg = inst.a, inst.b, inst.c, None
        base_cmd = f"# SETTABLE R({table_reg})[RK({key_arg})] := RK({val_arg})"

    commands = [
        base_cmd,
        "# 1. Prepare arguments for the library function",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TableOp set value {{}}",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TableOp.Table set from storage {STORAGE} {ROOT_PATH}.Registers[{table_reg}]",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TableOp.TableReg set value {table_reg}",
    ]
    commands.extend(_get_rk_operand_to_storage(inst, 'b' if op_name == 'settable' else 'c', f"{ROOT_PATH}.Temp.TableOp.Key"))
    
    if op_name == 'settable':
        commands.extend(_get_rk_operand_to_storage(inst, 'c', f"{ROOT_PATH}.Temp.TableOp.Value"))
    else: # gettable
        commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TableOp.DestReg set value {dest_reg}")

    commands.append(f"# 2. Call the library function")
    commands.append(f"function {namespace}:lib/table/{op_name}")

    return commands

def handle_setlist(inst: Instruction) -> list[str]:
    table_reg = inst.a
    num_items = inst.b
    batch_index = inst.c
    
    LFIELDS_PER_FLUSH = 50
    if num_items == 0:
        return ["# SETLIST with B=0 (to top of stack) is not yet supported."]

    start_index = (batch_index - 1) * LFIELDS_PER_FLUSH

    commands = [
        f"# SETLIST R({table_reg}), {num_items} items, batch {batch_index} (starts at index {start_index + 1})",
    ]

    for i in range(num_items):
        source_reg_index = table_reg + 1 + i
        table_key_value = start_index + 1 + i
        key_nbt = f'{{type:"number", value:{int(table_key_value * FLOAT_SCALE)}}}'
        
        commands.append(f"#  - Set table key {table_key_value} from R({source_reg_index})")
        commands.append(f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{table_reg}].value append value {{k:{key_nbt}, v:{{type:"nil", value:0}}}}')
        commands.append(f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{table_reg}].value[-1].v set from storage {STORAGE} {ROOT_PATH}.Registers[{source_reg_index}]')

    return commands


def handle_len(inst: Instruction) -> list[str]:
    dest_reg = inst.a
    source_reg = inst.b
    namespace = STORAGE.split(':')[0]
    
    commands = [
        f'# LEN R({dest_reg}) := len(R({source_reg}))',
        '# 1. Prepare operand and destination info',
        f'data modify storage {STORAGE} {ROOT_PATH}.Temp.LenOp set value {{}}',
        f'data modify storage {STORAGE} {ROOT_PATH}.Temp.LenOp.Operand set from storage {STORAGE} {ROOT_PATH}.Registers[{source_reg}]',
        f'data modify storage {STORAGE} {ROOT_PATH}.Temp.LenOp.DestReg set value {dest_reg}',
        
        '# 2. Call the library function to perform the calculation',
        f'function {namespace}:lib/op/len',
    ]
    return commands

def handle_self(inst: Instruction) -> list[str]:
    reg_a = inst.a
    table_reg = inst.b
    key_arg = inst.c
    namespace = STORAGE.split(':')[0]
    
    commands = [
        f'# SELF R({reg_a}), R({table_reg}), RK({key_arg})',
        
        '# Step 1: R(A+1) := R(B) -- Set up the "self" argument for the upcoming CALL',
        f'data modify storage {STORAGE} {ROOT_PATH}.Registers[{reg_a + 1}] set from storage {STORAGE} {ROOT_PATH}.Registers[{table_reg}]',
        
        '# Step 2: R(A) := R(B)[RK(C)] -- Get the method from the table',
        '# We will reuse the GETTABLE library function for this part.',
        '# 2a. Prepare arguments for gettable',
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TableOp set value {{}}",
        f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TableOp.Table set from storage {STORAGE} {ROOT_PATH}.Registers[{table_reg}]",
    ]
    commands.extend(_get_rk_operand_to_storage(inst, 'c', f"{ROOT_PATH}.Temp.TableOp.Key"))
    commands.append(f"data modify storage {STORAGE} {ROOT_PATH}.Temp.TableOp.DestReg set value {reg_a}")
    
    commands.append(f"function {namespace}:lib/table/gettable")
    
    return commands


OP_HANDLERS = {
    "LOADK": handle_loadk,
    "MOVE": handle_move,
    "GETGLOBAL": handle_getglobal,
    "SETGLOBAL": handle_setglobal,
    "CALL": handle_call,
    "RETURN": handle_return,
    "JMP": handle_jmp,
    "CLOSURE": handle_closure,
    "ADD": lambda i: _generate_binary_arithmetic(i, 'add'),
    "SUB": lambda i: _generate_binary_arithmetic(i, 'sub'),
    "MUL": lambda i: _generate_binary_arithmetic(i, 'mul'),
    "DIV": lambda i: _generate_binary_arithmetic(i, 'div'),
    "MOD": lambda i: _generate_binary_arithmetic(i, 'mod'),
    "POW": lambda i: _generate_binary_arithmetic(i, 'pow'),
    "UNM": handle_unm,
    "EQ": lambda i: _generate_comparison_op(i, 'eq'),
    "LT": lambda i: _generate_comparison_op(i, 'lt'),
    "LE": lambda i: _generate_comparison_op(i, 'le'),
    "FORPREP": handle_forprep,
    "FORLOOP": handle_forloop,
    "CONCAT": handle_concat,
    "LOADBOOL": handle_loadbool,
    "TEST": lambda i: _generate_test_op(i, 'test'),
    "TESTSET": lambda i: _generate_test_op(i, 'testset'),
    "LOADNIL": handle_loadnil,
    "NOT": handle_not,
    "NEWTABLE": handle_newtable,
    "GETTABLE": lambda i: _prepare_table_op(i, 'gettable'),
    "SETTABLE": lambda i: _prepare_table_op(i, 'settable'),
    "SETLIST": handle_setlist,
    "LEN": handle_len,
    "SELF": handle_self,
}