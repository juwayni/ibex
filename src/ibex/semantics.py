from .ast import *

class SymbolTable:
    def __init__(self, parent=None):
        self.symbols = {}
        self.parent = parent

    def define(self, name, type_info):
        self.symbols[name] = type_info

    def resolve(self, name):
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.resolve(name)
        return None

class SemanticAnalyzer:
    def __init__(self):
        self.globals = SymbolTable()
        self.define_builtins()
        self.current_scope = self.globals
        self.errors = []

    def define_builtins(self):
        self.globals.define("print", ("function", [("val", "any")], "none"))

    def analyze(self, program):
        for stmt in program.statements:
            self.collect_definitions(stmt)

        for stmt in program.statements:
            self.visit(stmt)

        if self.errors:
            raise Exception("\n".join(self.errors))

    def collect_definitions(self, node):
        if isinstance(node, FnDecl):
            self.globals.define(node.name, ("function", node.params, node.return_type))
        elif isinstance(node, TypeDecl):
            self.globals.define(node.name, ("type", node.fields, node.variants))
        elif isinstance(node, EffectDecl):
            self.globals.define(node.name, ("effect", node.operations))
        elif isinstance(node, ImportStmt):
            name = node.alias or node.path.split(".")[-1]
            self.globals.define(name, ("module", node.path, node.is_foreign))

    def visit(self, node):
        if isinstance(node, FnDecl):
            self.visit_function(node)
        elif isinstance(node, LetStmt):
            init_type = self.visit_expr(node.initializer)
            if node.type_expr and init_type and node.type_expr != init_type:
                self.errors.append(f"Type mismatch for {node.name}: expected {node.type_expr}, got {init_type}")
            self.current_scope.define(node.name, node.type_expr or init_type)
        elif isinstance(node, IfStmt):
            self.visit_expr(node.condition)
            self.visit_block(node.then_branch)
            if node.else_branch: self.visit_block(node.else_branch)
        elif isinstance(node, WhileStmt):
            self.visit_expr(node.condition)
            self.visit_block(node.body)
        elif isinstance(node, ForStmt):
            self.current_scope = SymbolTable(self.current_scope)
            self.current_scope.define(node.iterator, "any") # Simplified
            self.visit_expr(node.iterable)
            self.visit_block(node.body)
            self.current_scope = self.current_scope.parent
        elif isinstance(node, ReturnStmt):
            if node.value: self.visit_expr(node.value)
        elif isinstance(node, Expression):
            self.visit_expr(node)

    def visit_function(self, node):
        self.current_scope = SymbolTable(self.current_scope)
        for param_name, param_type in node.params:
            self.current_scope.define(param_name, param_type)
        self.visit_block(node.body)
        self.current_scope = self.current_scope.parent

    def visit_block(self, block):
        for stmt in block:
            self.visit(stmt)

    def visit_expr(self, node):
        if isinstance(node, Literal):
            if isinstance(node.value, int): return "int"
            if isinstance(node.value, float): return "float"
            if isinstance(node.value, str): return "string"
            if isinstance(node.value, bool): return "bool"
            return "none"

        if isinstance(node, Identifier):
            type_info = self.current_scope.resolve(node.name)
            if not type_info:
                self.errors.append(f"Undefined identifier: {node.name}")
                return "any"
            return type_info

        if isinstance(node, BinaryExpr):
            from .lexer import TokenType
            if node.operator.type == TokenType.DOT:
                # Member access: simplified resolution
                left_type = self.visit_expr(node.left)
                # If left is a module, we don't strictly check the member in this prototype
                return "any"

            left = self.visit_expr(node.left)
            right = self.visit_expr(node.right)
            return left

        if isinstance(node, CallExpr):
            self.visit_expr(node.callee)
            for arg in node.args:
                if isinstance(arg, Expression):
                    self.visit_expr(arg)
            return "any"

        if isinstance(node, PerformExpr):
            return "any"

        if isinstance(node, HandleStmt):
            self.visit_block(node.body)
            for op, params, h_body in node.handlers:
                self.visit(h_body)
            return "any"

        return "any"
