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
            ret_type = "int" if func.name == "main" else "void*"
            self.output.append(f'{ret_type} {func.name}({params});')
        self.output.append("")

        for func in self.ir.functions:
            self.generate_function(func)

        return "\n".join(self.output)

    def generate_function(self, func):
        params = ", ".join([f"void* {p[0]}" for p in func.params])
        ret_type = "int" if func.name == "main" else "void*"
        self.output.append(f"{ret_type} {func.name}({params}) {{")

        # Declare all registers and variables used in the function to avoid goto issues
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

    def generate_instruction(self, instr):
        if instr.op == IROp.CONST:
            val = instr.args[0]
            if isinstance(val, str):
                self.output.append(f"    {instr.result} = ibex_string_create(\"{val}\");")
            elif val is None:
                self.output.append(f"    {instr.result} = NULL;")
            elif isinstance(val, bool):
                self.output.append(f"    {instr.result} = (void*)(uintptr_t){'true' if val else 'false'};")
            else:
                self.output.append(f"    {instr.result} = (void*)(uintptr_t){val};")

        elif instr.op == IROp.LOAD:
            self.output.append(f"    {instr.result} = (void*){instr.args[0]};")

        elif instr.op == IROp.STORE:
            self.output.append(f"    {instr.args[0]} = {instr.args[1]};")

        elif instr.op == IROp.ADD:
            self.output.append(f"    {instr.result} = (void*)((uintptr_t){instr.args[0]} + (uintptr_t){instr.args[1]});")

        elif instr.op == IROp.EQ:
            self.output.append(f"    {instr.result} = (void*)(uintptr_t)((uintptr_t){instr.args[0]} == (uintptr_t){instr.args[1]});")

        elif instr.op == IROp.CALL:
            callee = instr.args[0]
            if isinstance(callee, str) and callee.startswith("cpp."):
                callee = callee[4:].replace(".", "::")

            args = ", ".join(map(str, instr.args[1:]))
            if callee == "ibex_print_str":
                 self.output.append(f"    ibex_print_str((IbexString*){instr.args[1]});")
                 self.output.append(f"    {instr.result} = NULL;")
            elif callee == "ibex_string_concat":
                 self.output.append(f"    {instr.result} = ibex_string_concat((IbexString*){instr.args[1]}, (IbexString*){instr.args[2]});")
            else:
                 if isinstance(callee, str) and callee.startswith("v"):
                      self.output.append(f"    {instr.result} = ((void*(*)(void*)){callee})({args});")
                 else:
                      self.output.append(f"    {instr.result} = {callee}({args});")

        elif instr.op == IROp.FFICALL:
            module = instr.args[0]
            func_name = instr.args[1]
            # Convert args to C literals if not registers
            c_args = []
            for a in instr.args[2:]:
                if isinstance(a, str) and a.startswith("v"): c_args.append(a)
                else: c_args.append(f"(void*)\"{a}\"")

            args_list = ", ".join(c_args)
            if args_list:
                self.output.append(f"    void* ffi_args_{instr.result}[] = {{{args_list}}};")
                self.output.append(f"    {instr.result} = ibex_ffi_call(\"{module}\", \"{func_name}\", {len(instr.args)-2}, ffi_args_{instr.result});")
            else:
                self.output.append(f"    {instr.result} = ibex_ffi_call(\"{module}\", \"{func_name}\", 0, NULL);")

        elif instr.op == IROp.RET:
            val = instr.args[0]
            if val is None:
                 self.output.append("    return 0;")
            else:
                 self.output.append(f"    return {val};")

        elif instr.op == IROp.BR:
            self.output.append(f"    if ({instr.args[0]}) goto {instr.args[1]}; else goto {instr.args[2]};")

        elif instr.op == IROp.JMP:
            self.output.append(f"    goto {instr.args[0]};")
