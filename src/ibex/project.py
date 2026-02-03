import os
import sys
from .lexer import Lexer
from .parser import Parser
from .semantics import Semantics
from .ir_gen import IRGen
from .codegen_c import CBackend
from .diagnostics import Diagnostics
from .ast import Program, modDecl

class Project:
    def __init__(self, root_dir):
        self.root_dir = os.path.abspath(root_dir)
        self.diagnostics = Diagnostics()
        self.programs = {}
        self.entry_module = None

    def load_file(self, filepath):
        filepath = os.path.abspath(filepath)
        rel_path = os.path.relpath(filepath, self.root_dir)
        mod_name = rel_path.replace(".ibx", "").replace("/", ".").replace("\\", ".")
        if mod_name == ".": mod_name = "main"

        with open(filepath, 'r') as f:
            source = f.read()

        lexer = Lexer(source, self.diagnostics, filepath)
        tokens = lexer.scan_tokens()
        parser = Parser(tokens, self.diagnostics)
        prog = parser.parse()

        wrapped = Program([modDecl(mod_name, prog.statements)])
        self.programs[mod_name] = wrapped
        return mod_name

    def compile(self, main_file):
        self.entry_module = self.load_file(main_file)

        # We only load other files if we are in project mode or if they are explicitly needed?
        # For now, let's keep loading everything in root but track entry module.
        for root, dirs, files in os.walk(self.root_dir):
            for file in files:
                if file.endswith(".ibx"):
                    full_path = os.path.abspath(os.path.join(root, file))
                    if full_path != os.path.abspath(main_file):
                         self.load_file(full_path)

        full_prog = Program([])
        for name, prog in self.programs.items():
            full_prog.statements.extend(prog.statements)

        # Semantics
        sem = Semantics(full_prog, self.diagnostics)
        sem.analyze()

        if self.diagnostics.has_errors():
            self.diagnostics.dump()
            return None

        # IR
        ir_gen = IRGen()
        ir_module = ir_gen.generate(full_prog)
        ir_module.entry_module = self.entry_module
        return ir_module
