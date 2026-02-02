class IRInstruction:
    pass

class IRFunc:
    def __init__(self, name, args, instructions):
        self.name = name
        self.args = args
        self.instructions = instructions

class IRProgram:
    def __init__(self, functions):
        self.functions = functions

# In a full implementation, the AST would be lowered to this IR
# and then the IR would be used for optimizations and codegen.
