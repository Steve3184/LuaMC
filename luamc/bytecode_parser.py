import struct
from typing import List, Any, Optional

LUA_T_NIL = 0
LUA_T_BOOLEAN = 1
LUA_T_NUMBER = 3
LUA_T_STRING = 4

class LuaFunctionPrototype:
    def __init__(self):
        self.source_name: str = ""
        self.line_defined: int = 0
        self.last_line_defined: int = 0
        self.num_upvalues: int = 0
        self.num_params: int = 0
        self.is_vararg: int = 0
        self.max_stack_size: int = 0
        self.instructions: List[int] = []
        self.constants: List[Any] = []
        self.prototypes: List['LuaFunctionPrototype'] = []

        self.line_info: List[int] = []
        self.local_vars: List[dict] = []
        self.upvalue_names: List[str] = []

    def __repr__(self) -> str:
        s_name = self.source_name if self.source_name else "<main>"
        return f"<Prototype for '{s_name}' [{self.line_defined}-{self.last_line_defined}]>"

class BytecodeParser:
    def __init__(self, filepath: str):
        try:
            with open(filepath, 'rb') as f:
                self.data = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Error: The file '{filepath}' was not found.")
        self.offset = 0
        
        self.sizeof_int = 0
        self.sizeof_size_t = 0
        self.sizeof_instruction = 0
        self.sizeof_lua_number = 0
        
        self.main_prototype: Optional[LuaFunctionPrototype] = None

    def _read(self, size: int) -> bytes:
        if self.offset + size > len(self.data):
            raise EOFError("Unexpected end of file while reading data.")
        chunk = self.data[self.offset : self.offset + size]
        self.offset += size
        return chunk

    def _read_byte(self) -> int:
        return struct.unpack('<B', self._read(1))[0]

    def _read_int(self) -> int:
        data = self._read(self.sizeof_int)
        if self.sizeof_int == 4:
            return struct.unpack('<i', data)[0]
        elif self.sizeof_int == 8:
            return struct.unpack('<q', data)[0]
        raise ValueError(f"Unsupported int size: {self.sizeof_int}")

    def _read_size_t(self) -> int:
        data = self._read(self.sizeof_size_t)
        if self.sizeof_size_t == 4:
            return struct.unpack('<I', data)[0]
        elif self.sizeof_size_t == 8:
            return struct.unpack('<Q', data)[0]
        raise ValueError(f"Unsupported size_t size: {self.sizeof_size_t}")

    def _read_instruction(self) -> int:
        data = self._read(self.sizeof_instruction)
        if self.sizeof_instruction == 4:
            return struct.unpack('<I', data)[0]
        raise ValueError(f"Unsupported instruction size: {self.sizeof_instruction}")

    def _read_lua_number(self) -> float:
        data = self._read(self.sizeof_lua_number)
        if self.sizeof_lua_number == 8: # double
            return struct.unpack('<d', data)[0]
        elif self.sizeof_lua_number == 4: # float
            return struct.unpack('<f', data)[0]
        raise ValueError(f"Unsupported lua_Number size: {self.sizeof_lua_number}")

    def _read_string(self) -> str:
        size = self._read_size_t()
        if size == 0:
            return ""
        string_block = self._read(size)
        return string_block[:-1].decode('utf-8', errors='replace')

    def parse(self) -> LuaFunctionPrototype:
        self._parse_header()
        self.main_prototype = self._parse_function_prototype()
        if self.offset < len(self.data):
            print(f"Warning: {len(self.data) - self.offset} trailing bytes left in file.")
        return self.main_prototype

    def _parse_header(self):
        if self._read(4) != b'\x1bLua':
            raise ValueError("Invalid signature: Not a Lua bytecode file.")

        version = self._read_byte()
        if version != 0x51:
            raise ValueError(f"Unsupported Lua version (0x{version:X}). Only Lua 5.1 (0x51) is supported.")

        self._read_byte() # Format version

        endianness = self._read_byte()
        if endianness != 1:
            raise ValueError("Unsupported endianness. Only little-endian is supported.")

        self.sizeof_int = self._read_byte()
        self.sizeof_size_t = self._read_byte()
        self.sizeof_instruction = self._read_byte()
        self.sizeof_lua_number = self._read_byte()
        
        integral_flag = self._read_byte()
        if integral_flag != 0:
             raise ValueError("Unsupported number format. This parser requires floating-point numbers.")
        
    def _parse_function_prototype(self) -> LuaFunctionPrototype:
        proto = LuaFunctionPrototype()

        proto.source_name = self._read_string()
        proto.line_defined = self._read_int()
        proto.last_line_defined = self._read_int()
        proto.num_upvalues = self._read_byte()
        proto.num_params = self._read_byte()
        proto.is_vararg = self._read_byte()
        proto.max_stack_size = self._read_byte()

        num_instructions = self._read_int()
        proto.instructions = [self._read_instruction() for _ in range(num_instructions)]

        num_constants = self._read_int()
        for _ in range(num_constants):
            const_type = self._read_byte()
            if const_type == LUA_T_NIL:
                proto.constants.append(None)
            elif const_type == LUA_T_BOOLEAN:
                proto.constants.append(self._read_byte() != 0)
            elif const_type == LUA_T_NUMBER:
                proto.constants.append(self._read_lua_number())
            elif const_type == LUA_T_STRING:
                proto.constants.append(self._read_string())
            else:
                raise TypeError(f"Unknown constant type ID: {const_type} at offset {self.offset-1}")

        num_prototypes = self._read_int()
        proto.prototypes = [self._parse_function_prototype() for _ in range(num_prototypes)]

        if self.offset == len(self.data):
            return proto

        num_lines = self._read_int()
        proto.line_info = [self._read_int() for _ in range(num_lines)]

        num_locals = self._read_int()
        for _ in range(num_locals):
            proto.local_vars.append({
                "varname": self._read_string(),
                "startpc": self._read_int(),
                "endpc": self._read_int(),
            })

        num_upvalues = self._read_int()
        proto.upvalue_names = [self._read_string() for _ in range(num_upvalues)]

        return proto