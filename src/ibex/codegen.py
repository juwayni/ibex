from .ir import *

class CBackend:
    def __init__(self, ir_program):
        self.ir = ir_program
        self.output = []

    def generate(self):
        self.output.append('#include "ibex/runtime.h"')
        self.output.append("")

        for func in self.ir.functions:
            self.generate_function(func)

        return "\n".join(self.output)

    def generate_function(self, func):
        params = ", ".join([f"void* {p[0]}" for p in func.params]) # Simplified: all void* in runtime
        self.output.append(f"void* {func.name}({params}) {{")

        for instr in func.instructions:
            self.generate_instruction(instr)

        self.output.append("}")
        self.output.append("")

    def generate_instruction(self, instr):
        if isinstance(instr, IRConstant):
            val = instr.value
            if isinstance(val, str): val = f'"{val}"'
            elif val is None: val = "NULL"
            self.output.append(f"    void* {instr.result} = (void*){val};")

        elif isinstance(instr, IRBinary):
            op = instr.op
            if op == "=": op = "==" # Simplified: treat assignment as equality in IR -> C lowering if it appears as binary
            self.output.append(f"    void* {instr.result} = (void*)((size_t){instr.left} {op} (size_t){instr.right});")

        elif isinstance(instr, IRCall):
            args = ", ".join(instr.args)
            callee = instr.callee
            # Handle identifiers if callee is a register
            self.output.append(f"    void* {instr.result} = {callee}({args});")

        elif isinstance(instr, IRFFICall):
            args_list = ", ".join(instr.args)
            self.output.append(f"    void* {instr.result} = ibex_ffi_call(\"{instr.module}\", \"{instr.func}\", {len(instr.args)}, (void*[]){{{args_list}}});")

        elif isinstance(instr, IRLoad):
            self.output.append(f"    void* {instr.result} = {instr.name};")

        elif isinstance(instr, IRStore):
            self.output.append(f"    void* {instr.name} = {instr.value};")

        elif isinstance(instr, IRReturn):
            self.output.append(f"    return {instr.value if instr.value else 'NULL'};")

        elif isinstance(instr, IRLabel):
            self.output.append(f"{instr.name}:")

        elif isinstance(instr, IRJump):
            self.output.append(f"    goto {instr.target};")

        elif isinstance(instr, IRBranch):
            self.output.append(f"    if ({instr.cond}) goto {instr.then_target}; else goto {instr.else_target};")
