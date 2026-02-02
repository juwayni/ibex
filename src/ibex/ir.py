class IRInstruction:
    def __init__(self, result=None):
        self.result = result

class IRConstant(IRInstruction):
    def __init__(self, value, result):
        super().__init__(result)
        self.value = value
    def __repr__(self): return f"{self.result} = const {self.value}"

class IRBinary(IRInstruction):
    def __init__(self, op, left, right, result):
        super().__init__(result)
        self.op = op
        self.left = left
        self.right = right
    def __repr__(self): return f"{self.result} = {self.op} {self.left}, {self.right}"

class IRCall(IRInstruction):
    def __init__(self, callee, args, result):
        super().__init__(result)
        self.callee = callee
        self.args = args
    def __repr__(self): return f"{self.result} = call {self.callee}({', '.join(map(str, self.args))})"

class IRFFICall(IRInstruction):
    def __init__(self, lang, module, func, args, result):
        super().__init__(result)
        self.lang = lang
        self.module = module
        self.func = func
        self.args = args
    def __repr__(self): return f"{self.result} = ffi_{self.lang} {self.module}.{self.func}({', '.join(map(str, self.args))})"

class IRLoad(IRInstruction):
    def __init__(self, name, result):
        super().__init__(result)
        self.name = name
    def __repr__(self): return f"{self.result} = load {self.name}"

class IRStore(IRInstruction):
    def __init__(self, name, value):
        super().__init__()
        self.name = name
        self.value = value
    def __repr__(self): return f"store {self.name}, {self.value}"

class IRReturn(IRInstruction):
    def __init__(self, value):
        super().__init__()
        self.value = value
    def __repr__(self): return f"ret {self.value}"

class IRLabel(IRInstruction):
    def __init__(self, name):
        super().__init__()
        self.name = name
    def __repr__(self): return f"label {self.name}"

class IRJump(IRInstruction):
    def __init__(self, target):
        super().__init__()
        self.target = target
    def __repr__(self): return f"jmp {self.target}"

class IRBranch(IRInstruction):
    def __init__(self, cond, then_target, else_target):
        super().__init__()
        self.cond = cond
        self.then_target = then_target
        self.else_target = else_target
    def __repr__(self): return f"br {self.cond}, {self.then_target}, {self.else_target}"

class IRFunction:
    def __init__(self, name, params):
        self.name = name
        self.params = params # List of (name, type)
        self.instructions = []

    def add(self, instr):
        self.instructions.append(instr)

class IRProgram:
    def __init__(self):
        self.functions = []
        self.globals = []

    def add_function(self, func):
        self.functions.append(func)
