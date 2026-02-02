from .codegen import CBackend
from .ir import *

class CPPBackend(CBackend):
    def __init__(self, ir_program):
        super().__init__(ir_program)

    def generate(self):
        self.output.append('#include "runtime/runtime.h"')
        self.output.append("#include <iostream>")
        self.output.append("#include <vector>")
        self.output.append("#include <string>")
        self.output.append("")
        self.output.append('extern "C" {')

        # Forward declarations
        for func in self.ir.functions:
            params = ", ".join([f"void* {p[0]}" for p in func.params])
            ret_type = "int" if func.name == "main" else "void*"
            self.output.append(f"  {ret_type} {func.name}({params});")
        self.output.append("}")
        self.output.append("")

        for func in self.ir.functions:
            self.generate_function(func)

        return "\n".join(self.output)

    def generate_function(self, func):
        params = ", ".join([f"void* {p[0]}" for p in func.params])
        ret_type = "int" if func.name == "main" else "void*"
        self.output.append(f'extern "C" {ret_type} {func.name}({params}) {{')

        symbols = set()
        for instrs in func.blocks.values():
            for instr in instrs:
                if instr.result: symbols.add(instr.result)
                if instr.op == IROp.STORE: symbols.add(instr.args[0])
                for arg in instr.args:
                    if isinstance(arg, str) and arg.startswith("v"): symbols.add(arg)

        for symbol in sorted(list(symbols)):
            self.output.append(f"    void* {symbol} = NULL;")

        for block_label, instrs in func.blocks.items():
            if block_label != "entry":
                self.output.append(f"{block_label}:")
            for instr in instrs:
                self.generate_instruction(instr)

        self.output.append("}")
        self.output.append("")
