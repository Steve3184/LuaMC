from dataclasses import dataclass
from typing import List, Any, Dict

SIZE_OP = 6
SIZE_A  = 8
SIZE_B  = 9
SIZE_C  = 9
SIZE_Bx = 18

POS_OP  = 0
POS_A   = POS_OP + SIZE_OP  # 6
POS_C   = POS_A + SIZE_A    # 14
POS_B   = POS_C + SIZE_C    # 23
POS_Bx  = POS_C             # 14

# MAXARG_sBx = ((1 << SIZE_Bx) - 1) >> 1
MAXARG_sBx = 131071

# RK (Register or Constant) bit
BITRK = 1 << (SIZE_B - 1)  # 256

@dataclass
class Instruction:
    line: int
    raw: int
    op_name: str
    
    a: int
    b: int | None = None
    c: int | None = None
    bx: int | None = None
    sbx: int | None = None

    extra: Dict[str, Any] = None

    def is_b_constant(self) -> bool:
        return self.b is not None and (self.b & BITRK) != 0

    def is_c_constant(self) -> bool:
        return self.c is not None and (self.c & BITRK) != 0

    def get_b_k_index(self) -> int:
        return self.b & ~BITRK

    def get_c_k_index(self) -> int:
        return self.c & ~BITRK

OPCODE_NAMES = [
    "MOVE", "LOADK", "LOADBOOL", "LOADNIL", "GETUPVAL", "GETGLOBAL", "GETTABLE",
    "SETGLOBAL", "SETUPVAL", "SETTABLE", "NEWTABLE", "SELF", "ADD", "SUB",
    "MUL", "DIV", "MOD", "POW", "UNM", "NOT", "LEN", "CONCAT", "JMP", "EQ",
    "LT", "LE", "TEST", "TESTSET", "CALL", "TAILCALL", "RETURN", "FORLOOP",
    "FORPREP", "TFORLOOP", "SETLIST", "CLOSE", "CLOSURE", "VARARG"
]

iABC, iABx, iAsBx = 0, 1, 2
OPCODE_MODES = [
    iABC, iABx, iABC, iABC, iABC, iABx, iABC, iABx, iABC, iABC, iABC, iABC,
    iABC, iABC, iABC, iABC, iABC, iABC, iABC, iABC, iABC, iABC, iAsBx, iABC,
    iABC, iABC, iABC, iABC, iABC, iABC, iABC, iAsBx, iAsBx, iABC, iABC, iABC,
    iABx, iABC
]

def decode_instruction(raw_inst: int, line: int) -> Instruction:
    op = (raw_inst >> POS_OP) & ((1 << SIZE_OP) - 1)
    a =  (raw_inst >> POS_A)  & ((1 << SIZE_A) - 1)
    c =  (raw_inst >> POS_C)  & ((1 << SIZE_C) - 1)
    b =  (raw_inst >> POS_B)  & ((1 << SIZE_B) - 1)
    bx = (raw_inst >> POS_Bx) & ((1 << SIZE_Bx) - 1)

    if not (0 <= op < len(OPCODE_NAMES)):
        raise ValueError(f"Invalid opcode value: {op}")
    op_name = OPCODE_NAMES[op]
    mode = OPCODE_MODES[op]

    if mode == iABC:
        return Instruction(line, raw_inst, op_name, a=a, b=b, c=c)
    elif mode == iABx:
        return Instruction(line, raw_inst, op_name, a=a, bx=bx)
    elif mode == iAsBx:
        sbx = bx - MAXARG_sBx
        return Instruction(line, raw_inst, op_name, a=a, sbx=sbx)
    else:
        raise TypeError(f"Unknown instruction mode for opcode {op_name}")