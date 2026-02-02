from .ir import *

class CBackend:
    def __init__(self, ir_program):
        self.ir = ir_program
        self.output = []

    def generate(self):
        self.output.append('#include "runtime/runtime.h"')
        self.output.append("")

        # Declarations
        for func in self.ir.functions:
            params = ", ".join([f"void* {p[0]}" for p in func.params])
            self.output.append(f"void* {func.name}({params});")
        self.output.append("")

        for func in self.ir.functions:
            self.generate_function(func)

        return "\n".join(self.output)

    def generate_function(self, func):
        params = ", ".join([f"void* {p[0]}" for p in func.params])
        self.output.append(f"void* {func.name}({params}) {{")

        for block_label, instrs in func.blocks.items():
            if block_label != "entry":
                self.output.append(f"{block_label}:")
            for instr in instrs:
                self.generate_instruction(instr)

        self.output.append("}")
        self.output.append("")

    def generate_instruction(self, instr):
        if instr.op == IROp.CONST:
            val = instr.args[0]
            if isinstance(val, str):
                self.output.append(f"    void* {instr.result} = ibex_string_create(\"{val}\");")
            elif val is None:
                self.output.append(f"    void* {instr.result} = NULL;")
            elif isinstance(val, bool):
                self.output.append(f"    void* {instr.result} = (void*)(uintptr_t){'true' if val else 'false'};")
            else:
                self.output.append(f"    void* {instr.result} = (void*)(uintptr_t){val};")

        elif instr.op == IROp.LOAD:
            self.output.append(f"    void* {instr.result} = {instr.args[0]};")

        elif instr.op == IROp.STORE:
            self.output.append(f"    void* {instr.args[0]} = {instr.args[1]};")

        elif instr.op == IROp.ADD:
            self.output.append(f"    void* {instr.result} = (void*)((uintptr_t){instr.args[0]} + (uintptr_t){instr.args[1]});")

        elif instr.op == IROp.EQ:
            self.output.append(f"    void* {instr.result} = (void*)(uintptr_t)((uintptr_t){instr.args[0]} == (uintptr_t){instr.args[1]});")

        elif instr.op == IROp.CALL:
            callee = instr.args[0]
            args = ", ".join(map(str, instr.args[1:]))
            if callee == "ibex_print_str":
                 self.output.append(f"    ibex_print_str((IbexString*){instr.args[1]});")
                 self.output.append(f"    void* {instr.result} = NULL;")
            elif callee == "ibex_string_concat":
                 self.output.append(f"    void* {instr.result} = ibex_string_concat((IbexString*){instr.args[1]}, (IbexString*){instr.args[2]});")
            else:
                 # Cast to function pointer if it's a register
                 if isinstance(callee, str) and callee.startswith("v"):
                      self.output.append(f"    void* {instr.result} = ((void*(*)(void*)){callee})({args});")
                 else:
                      self.output.append(f"    void* {instr.result} = {callee}({args});")

        elif instr.op == IROp.FFICALL:
            module = instr.args[0]
            func = instr.args[1]
            args_list = ", ".join(map(str, instr.args[2:]))
            self.output.append(f"    void* {instr.result} = ibex_ffi_call(\"{module}\", \"{func}\", {len(instr.args)-2}, (void*[]){{{args_list}}});")

        elif instr.op == IROp.RET:
            val = instr.args[0]
            if val is None: val = "NULL"
            self.output.append(f"    return {val};")

        elif instr.op == IROp.BR:
            self.output.append(f"    if ({instr.args[0]}) goto {instr.args[1]}; else goto {instr.args[2]};")

        elif instr.op == IROp.JMP:
            self.output.append(f"    goto {instr.args[0]};")
