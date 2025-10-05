from .bytecode_parser import LuaFunctionPrototype
from .mc_writer import MCWriter
from .op_handlers import OP_HANDLERS, VIRTUAL_PLAYER, FLOAT_SCALE
from .instruction import decode_instruction

CHUNK_SIZE = 128

class Translator:
    def __init__(self, main_prototype: LuaFunctionPrototype, writer: MCWriter):
        self.main_proto = main_prototype
        self.writer = writer
        self.namespace = writer.namespace
        self.protos_map = {}

    def translate(self):
        print("[*] Starting translation process...")
        self._scan_and_translate_prototypes(self.main_proto, "main")

        self._process_main_tick_function()
        self._process_internal_setup()
        self._generate_prototype_dispatchers()

        print("[*] Translation complete!")

    def _scan_and_translate_prototypes(self, proto: LuaFunctionPrototype, proto_id: str):
        self.protos_map[proto_id] = proto
        
        self._generate_instruction_chunks(proto, proto_id)
        self._generate_prototype_setup_frame(proto, proto_id)
        
        for i, sub_proto in enumerate(proto.prototypes):
            sub_proto_id = f"{proto_id}_{i}"
            self._scan_and_translate_prototypes(sub_proto, sub_proto_id)
    
    def _generate_prototype_setup_frame(self, proto: LuaFunctionPrototype, proto_id: str):
        constants_nbt_list = [self._format_constant(c) for c in proto.constants]
        constants_nbt_str = ','.join(constants_nbt_list)
        
        registers_nbt_list = ['{type:"nil", value:0}'] * (proto.max_stack_size + 16)
        registers_nbt_str = ','.join(registers_nbt_list)
        
        commands = [
            f"# --- Environment Setup for Prototype: {proto_id} ---",
            f"# (num_params: {proto.num_params}, max_stack_size: {proto.max_stack_size})",
            "",
            "# 1. Load the constants for this function",
            f"data modify storage luamc:vm data.Constants set value [{constants_nbt_str}]",
            "",
            "# 2. Initialize the register frame with the correct size",
            f"data modify storage luamc:vm data.Registers set value [{registers_nbt_str}]",
            "",
            "# 3. Copy passed arguments from Temp.Args into the new register frame",
            "#    This is done by the translator generating specific commands for the expected number of params.",
        ]

        if proto.num_params > 0:
            commands.append(f"#    (max {proto.num_params} args will be copied if provided)")
            for i in range(proto.num_params):
                commands.append(f"execute if data storage luamc:vm {{data:{{Temp:{{Args:[{{}}]}}}}}} run data modify storage luamc:vm data.Registers[{i}] set from storage luamc:vm data.Temp.Args[{i}]")

        self.writer.write_function([f"prototypes/{proto_id}/setup_frame"], commands)

    def _format_constant(self, const):
        if const is None: return '{type:"nil", value:0}'
        if isinstance(const, bool): return f'{{type:"boolean", value:{1 if const else 0}b}}'
        if isinstance(const, (int, float)): return f'{{type:"number", value:{int(const * FLOAT_SCALE)}}}'
        if isinstance(const, str):
            escaped_str = const.replace('\\', '\\\\').replace('"', '\\"')
            return f'{{type:"string", value:"{escaped_str}"}}'
        return '{}'

    def _process_main_tick_function(self):
        self.writer.process_template("function/tick.mcfunction", {})
    def _process_internal_setup(self):
        substitutions = {"CHUNK_SIZE": CHUNK_SIZE, "FLOAT_SCALE": FLOAT_SCALE}
        self.writer.process_template("function/internal_setup.mcfunction", substitutions)

    def _generate_prototype_dispatchers(self):
        central_dispatcher_cmds = ["# --- Central Prototype Dispatcher ---", "# Reads CurrentProtoID and calls the correct prototype's tick function."]
        for proto_id in self.protos_map:
            central_dispatcher_cmds.append(f'execute if data storage luamc:vm {{data:{{CurrentProtoID:"{proto_id}"}}}} run function {self.namespace}:prototypes/{proto_id}/tick')
        self.writer.write_function(["vm", "execute_active_proto"], central_dispatcher_cmds)
        
        proto_jump_cmds = ["# --- Prototype Entry Dispatcher ---", "# Called by vm/call_closure to jump to the correct function start"]
        for proto_id, proto in self.protos_map.items():
            pc_offset = 0 if proto_id == "main" else (hash(proto_id) % 10000) * 1000
            proto_jump_cmds.append(f'execute if data storage luamc:vm {{data:{{Temp:{{Callable:{{proto_id:"{proto_id}"}}}}}}}} run scoreboard players set {VIRTUAL_PLAYER} luamc_pc {pc_offset}')

            proto_tick_cmds = [f"# --- Tick Dispatcher for Prototype: {proto_id} ---"]
            num_instructions = len(proto.instructions)
            for i in range(0, num_instructions, CHUNK_SIZE):
                start_pc = pc_offset + i
                end_pc = pc_offset + min(i + CHUNK_SIZE - 1, num_instructions - 1)
                chunk_idx = i // CHUNK_SIZE
                proto_tick_cmds.append(f"execute if score {VIRTUAL_PLAYER} luamc_pc matches {start_pc}..{end_pc} run function {self.namespace}:prototypes/{proto_id}/chunk_{chunk_idx}")
            self.writer.write_function([f"prototypes/{proto_id}/tick"], proto_tick_cmds)

        self.writer.write_function(["vm", "dispatch_proto_jump"], proto_jump_cmds)


    def _process_internal_setup(self):
        substitutions = {
            "CHUNK_SIZE": CHUNK_SIZE,
            "FLOAT_SCALE": FLOAT_SCALE,
        }
        self.writer.process_template("function/internal_setup.mcfunction", substitutions)


    def _generate_instruction_chunks(self, proto: LuaFunctionPrototype, proto_id: str):
        all_instructions = [decode_instruction(raw, i) for i, raw in enumerate(proto.instructions)]
        pc_offset = 0 if proto_id == "main" else (hash(proto_id) % 10000) * 1000
        
        for i in range(0, len(all_instructions), CHUNK_SIZE):
            chunk = all_instructions[i:i + CHUNK_SIZE]
            chunk_idx = i // CHUNK_SIZE
            
            chunk_commands = [f"# --- Proto: {proto_id} | Chunk {chunk_idx} (Instructions {i} to {i + len(chunk) - 1}) ---"]
            
            for inst in chunk:
                inst.extra = {
                    'constants': proto.constants,
                    'proto_id': proto_id 
                }
                handler = OP_HANDLERS.get(inst.op_name)
                
                inst_commands = []
                if handler:
                    inst_commands = handler(inst)
                else:
                    raise Exception("unknown op code: "+ inst.op_name + " PC: "+ str(pc_offset + inst.line))
                
                current_pc = pc_offset + inst.line
                sub_pc = current_pc % CHUNK_SIZE
                
                prefix = f"execute if score {VIRTUAL_PLAYER} luamc_pc matches {current_pc} run "
                for cmd in inst_commands:
                    if cmd.startswith("#"):
                        chunk_commands.append(f"#{'-'*20} PC: {current_pc} | {inst.op_name} {'-'*20}")
                        chunk_commands.append(cmd)
                    else:
                        chunk_commands.append(prefix + cmd)

            chunk_commands.append("")
            chunk_commands.append("# Default PC increment if no jump occurred")
            chunk_commands.append(f"execute unless score {VIRTUAL_PLAYER} luamc.flags matches 1.. run scoreboard players add {VIRTUAL_PLAYER} luamc_pc 1")
            
            self.writer.write_function([f"prototypes/{proto_id}/chunk_{chunk_idx}"], chunk_commands)