from .ast import *

class SymbolTable:
    def __init__(self, parent=None):
        self.symbols = {} # name -> (type, state)
        self.parent = parent

    def define(self, name, type_info, state="owned"):
        self.symbols[name] = (type_info, state)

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
        self.globals.define("print", ("function", [("val", "any")], "nil"))

    def analyze(self, program):
        for stmt in program.statements:
            self.collect_definitions(stmt)

        for stmt in program.statements:
            self.visit(stmt)

        if self.errors:
            raise Exception("\n".join(self.errors))

    def collect_definitions(self, node):
        if isinstance(node, funDecl):
            self.globals.define(node.name, ("function", node.params, node.return_type))
        elif isinstance(node, typeDecl):
            self.globals.define(node.name, ("type", node.fields, node.variants))
        elif isinstance(node, effectDecl):
            self.globals.define(node.name, ("effect", node.operations))
        elif isinstance(node, useStmt):
            name = node.alias or node.path.split(".")[-1]
            self.globals.define(name, ("module", node.path, node.is_foreign))

    def visit(self, node):
        if isinstance(node, funDecl):
            self.visit_function(node)
        elif isinstance(node, letStmt):
            init_type = self.visit_expr(node.initializer)
            state = "owned"
            # In a full impl, we'd check if initializer was moved
            self.current_scope.define(node.name, node.type_expr or init_type, state)
        elif isinstance(node, ifStmt):
            self.visit_expr(node.condition)
            self.visit_block(node.then_branch)
            if node.else_branch: self.visit_block(node.else_branch)
        elif isinstance(node, loopStmt):
            if node.iterator:
                self.current_scope = SymbolTable(self.current_scope)
                self.current_scope.define(node.iterator, "any")
                self.visit_expr(node.iterable)
            self.visit_block(node.body)
            if node.iterator:
                self.current_scope = self.current_scope.parent
        elif isinstance(node, returnStmt):
            if node.value: self.visit_expr(node.value)
        elif isinstance(node, Expression):
            self.visit_expr(node)

    def visit_function(self, node):
        self.current_scope = SymbolTable(self.current_scope)
        for p_name, p_type, is_var in node.params:
            self.current_scope.define(p_name, p_type)
        self.visit_block(node.body)
        self.current_scope = self.current_scope.parent

    def visit_block(self, block):
        if not block: return
        for stmt in block:
            self.visit(stmt)

    def visit_expr(self, node):
        if isinstance(node, literal):
            if isinstance(node.value, int): return "i32"
            if isinstance(node.value, float): return "f64"
            if isinstance(node.value, str): return "str"
            if isinstance(node.value, bool): return "bool"
            return "nil"

        if isinstance(node, identifier):
            res = self.current_scope.resolve(node.name)
            if not res:
                return "any"
            type_info, state = res
            if state == "moved":
                self.errors.append(f"Use of moved value: {node.name}")
            return type_info

        if isinstance(node, binaryExpr):
            left = self.visit_expr(node.left)
            right = self.visit_expr(node.right)
            return left

        if isinstance(node, callExpr):
            self.visit_expr(node.callee)
            return "any"

        if isinstance(node, doExpr):
            self.visit_block(node.body)
            return "any"

        return "any"
