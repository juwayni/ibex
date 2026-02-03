import re
from .ir import *

class CBackend:
    def __init__(self, ir_program):
        self.ir = ir_program
        self.output = []
        self.current_func = None
        self.func_names = set([self.safe_name(f.name) for f in ir_program.functions])
        self.entry_module = getattr(ir_program, 'entry_module', None)

    def safe_name(self, name):
        if not name: return "NULL"
        if isinstance(name, str) and name.startswith('"') and name.endswith('"'):
            return name
        name = name.replace(".", "__")
        return re.sub(r'[^a-zA-Z0-9_]', '_', name)

    def is_main_variant(self, name):
        s_name = self.safe_name(name)
        if s_name == "main" or s_name == "main__main": return True
        if self.entry_module and s_name == self.safe_name(f"{self.entry_module}.main"): return True
        return False

    def generate(self):
        self.output.append('#include "runtime/runtime.h"')
        self.output.append("")

        # Forward Declarations
        for func in self.ir.functions:
            params = ", ".join([f"void* {self.safe_name(p[0])}" for p in func.params])
            ret_type = "int" if self.is_main_variant(func.name) else "void*"
            self.output.append(f'{ret_type} {self.safe_name(func.name)}({params});')
        self.output.append("")

        for func in self.ir.functions:
            self.generate_function(func)

        # Main shim
        entry_main = None
        if self.entry_module:
             entry_main = self.safe_name(f"{self.entry_module}.main")

        if entry_main and entry_main in self.func_names:
            self.output.append("int main(int argc, char** argv) {")
            self.output.append(f"    return (int)(uintptr_t){entry_main}();")
            self.output.append("}")
        elif "main" in self.func_names:
            self.output.append("int main(int argc, char** argv) {")
            self.output.append("    return (int)(uintptr_t)main();")
            self.output.append("}")
        elif "main__main" in self.func_names:
            self.output.append("int main(int argc, char** argv) {")
            self.output.append("    return (int)(uintptr_t)main__main();")
            self.output.append("}")
        else:
             for f in sorted(list(self.func_names)):
                 if f.endswith("__main"):
                      self.output.append("int main(int argc, char** argv) {")
                      self.output.append(f"    return (int)(uintptr_t){f}();")
                      self.output.append("}")
                      break

        return "\n".join(self.output)

    def generate_function(self, func):
        self.current_func = func
        params = ", ".join([f"void* {self.safe_name(p[0])}" for p in func.params])
        ret_type = "int" if self.is_main_variant(func.name) else "void*"
        self.output.append(f"{ret_type} {self.safe_name(func.name)}({params}) {{")

        if self.is_main_variant(func.name):
             self.output.append("    ibex_ffi_init();")

        symbols = set()
        for instrs in func.blocks.values():
            for instr in instrs:
                if instr.result: symbols.add(instr.result)
                if instr.op == IROp.STORE: symbols.add(instr.args[0])
                for arg in instr.args:
                    if isinstance(arg, str) and (arg.startswith("v") or ("." in arg and " " not in arg)):
                        if '"' not in arg and "'" not in arg:
                            symbols.add(arg)

        for symbol in sorted(list(symbols)):
            s_name = self.safe_name(symbol)
            if s_name and s_name != "NULL" and s_name not in self.func_names:
                if not (s_name.startswith('"') and s_name.endswith('"')):
                    if s_name != "arg": # 'arg' is parameter in handlers
                        self.output.append(f"    void* {s_name} = NULL;")

        for block_label, instrs in func.blocks.items():
            if block_label != "entry":
                self.output.append(f"{block_label}:")
            for instr in instrs:
                self.generate_instruction(instr)

        self.output.append("}")
        self.output.append("")

    def generate_instruction(self, instr):
        res = self.safe_name(instr.result)

        if instr.op == IROp.CONST:
            val = instr.args[0]
            if isinstance(val, str):
                self.output.append(f"    {res} = ibex_string_create(\"{val}\");")
            elif val is None:
                self.output.append(f"    {res} = NULL;")
            elif isinstance(val, bool):
                self.output.append(f"    {res} = (void*)(uintptr_t){'true' if val else 'false'};")
            else:
                self.output.append(f"    {res} = (void*)(uintptr_t){val};")

        elif instr.op == IROp.LOAD:
            self.output.append(f"    {res} = (void*){self.safe_name(instr.args[0])};")

        elif instr.op == IROp.STORE:
            self.output.append(f"    {self.safe_name(instr.args[0])} = {self.safe_name(instr.args[1])};")

        elif instr.op == IROp.ADD:
            self.output.append(f"    {res} = (void*)((uintptr_t){self.safe_name(instr.args[0])} + (uintptr_t){self.safe_name(instr.args[1])});")

        elif instr.op == IROp.MUL:
            self.output.append(f"    {res} = (void*)((uintptr_t){self.safe_name(instr.args[0])} * (uintptr_t){self.safe_name(instr.args[1])});")

        elif instr.op == IROp.EQ:
            self.output.append(f"    {res} = (void*)(uintptr_t)((uintptr_t){self.safe_name(instr.args[0])} == (uintptr_t){self.safe_name(instr.args[1])});")

        elif instr.op == IROp.CALL:
            callee = self.safe_name(instr.args[0])
            args = ", ".join([self.safe_name(str(a)) for a in instr.args[1:]])
            if callee == "ibex_print_str":
                 self.output.append(f"    ibex_print_str((IbexString*){self.safe_name(instr.args[1])});")
                 if res != "NULL": self.output.append(f"    {res} = NULL;")
            elif callee == "ibex_string_concat":
                 self.output.append(f"    {res} = ibex_string_concat((IbexString*){self.safe_name(instr.args[1])}, (IbexString*){self.safe_name(instr.args[2])});")
            elif callee == "ibex_push_handler":
                 self.output.append(f"    ibex_push_handler({self.safe_name(instr.args[1])}, (IbexHandlerFunc){self.safe_name(instr.args[2])});")
            elif callee == "ibex_pop_handler":
                 self.output.append(f"    ibex_pop_handler();")
            elif callee == "ibex_perform":
                 data_arg = self.safe_name(instr.args[2]) if len(instr.args) > 2 else "NULL"
                 self.output.append(f"    {res} = ibex_perform({self.safe_name(instr.args[1])}, {data_arg});")
            else:
                 if callee in self.func_names:
                      self.output.append(f"    {res} = {callee}({args});")
                 else:
                      self.output.append(f"    {res} = ((void*(*)(...)){callee})({args});")

        elif instr.op == IROp.FFICALL:
            module = instr.args[0]
            func_name = instr.args[1]
            c_args = []
            for a in instr.args[2:]:
                if isinstance(a, str) and a.startswith("v"): c_args.append(self.safe_name(a))
                else: c_args.append(f"(void*)\"{a}\"")

            args_list = ", ".join(c_args)
            if args_list:
                self.output.append(f"    void* ffi_args_{res}[] = {{{args_list}}};")
                self.output.append(f"    {res} = ibex_ffi_call(\"{module}\", \"{func_name}\", {len(instr.args)-2}, ffi_args_{res});")
            else:
                self.output.append(f"    {res} = ibex_ffi_call(\"{module}\", \"{func_name}\", 0, NULL);")

        elif instr.op == IROp.RET:
            val = self.safe_name(instr.args[0])
            if self.is_main_variant(self.current_func.name):
                 self.output.append(f"    return (int)(uintptr_t){val};")
            else:
                 self.output.append(f"    return {val};")

        elif instr.op == IROp.BR:
            self.output.append(f"    if ({self.safe_name(instr.args[0])}) goto {instr.args[1]}; else goto {instr.args[2]};")

        elif instr.op == IROp.JMP:
            self.output.append(f"    goto {instr.args[0]};")

        elif instr.op == IROp.RETAIN:
            self.output.append(f"    ibex_retain({self.safe_name(instr.args[0])});")

        elif instr.op == IROp.RELEASE:
            self.output.append(f"    ibex_release({self.safe_name(instr.args[0])});")
