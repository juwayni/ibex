from enum import Enum, auto

class IROp(Enum):
    CONST = auto()
    ADD = auto()
    SUB = auto()
    MUL = auto()
    DIV = auto()
    LOAD = auto()
    STORE = auto()
    CALL = auto()
    FFICALL = auto()
    RET = auto()
    BR = auto()
    JMP = auto()
    LABEL = auto()
    PHI = auto()
    EQ = auto()
    RETAIN = auto()
    RELEASE = auto()

class IRInstruction:
    def __init__(self, op, result=None, args=None):
        self.op = op
        self.result = result
        self.args = args or []

    def __repr__(self):
        res = f"{self.result} = " if self.result else ""
        return f"{res}{self.op.name} {', '.join(map(str, self.args))}"

class IRFunction:
    def __init__(self, name, params):
        self.name = name
        self.params = params
        self.blocks = {} # label -> list of instructions
        self.current_block = "entry"
        self.blocks[self.current_block] = []

    def add(self, instr):
        self.blocks[self.current_block].append(instr)

    def set_block(self, label):
        self.current_block = label
        if label not in self.blocks:
            self.blocks[label] = []

class IRProgram:
    def __init__(self):
        self.functions = []

    def add_function(self, func):
        self.functions.append(func)
