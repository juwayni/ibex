from enum import Enum, auto
from .ast import *

class TypeKind(Enum):
    PRIMITIVE = auto()
    FUNCTION = auto()
    STRUCT = auto()
    ENUM = auto()
    INTERFACE = auto()
    GENERIC = auto()
    FOREIGN = auto()
    ARRAY = auto()
    NULLABLE = auto()
    ANY = auto()
    VOID = auto()

class IbexType:
    def __init__(self, kind, name, fields=None, params=None, ret_type=None, inner=None):
        self.kind = kind
        self.name = name
        self.fields = fields or {}
        self.params = params or []
        self.ret_type = ret_type
        self.inner = inner

    def __eq__(self, other):
        if not isinstance(other, IbexType): return False
        if self.kind == TypeKind.ANY or other.kind == TypeKind.ANY: return True
        return self.kind == other.kind and self.name == other.name

    def __repr__(self):
        return self.name

class Primitives:
    I32 = IbexType(TypeKind.PRIMITIVE, "i32")
    I64 = IbexType(TypeKind.PRIMITIVE, "i64")
    F64 = IbexType(TypeKind.PRIMITIVE, "f64")
    STR = IbexType(TypeKind.PRIMITIVE, "str")
    BOOL = IbexType(TypeKind.PRIMITIVE, "bool")
    VOID = IbexType(TypeKind.VOID, "void")
    ANY = IbexType(TypeKind.ANY, "any")

class Scope:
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
    def __init__(self, diagnostics):
        self.diagnostics = diagnostics
        self.globals = Scope()
        self.current_scope = self.globals
        self.define_builtins()

    def define_builtins(self):
        self.globals.define("print", IbexType(TypeKind.FUNCTION, "print", params=[Primitives.ANY], ret_type=Primitives.VOID))

    def analyze(self, program):
        for stmt in program.statements:
            self.collect_definitions(stmt)

        for stmt in program.statements:
            self.visit(stmt)

    def collect_definitions(self, node):
        if isinstance(node, funDecl):
            params = [Primitives.ANY for _ in node.params]
            self.globals.define(node.name, IbexType(TypeKind.FUNCTION, node.name, params=params, ret_type=Primitives.ANY))
        elif isinstance(node, typeDecl):
            self.globals.define(node.name, IbexType(TypeKind.STRUCT, node.name))
        elif isinstance(node, useStmt):
            name = node.alias or node.path.split(".")[-1]
            kind = TypeKind.FOREIGN
            if node.path.startswith("jvm"): kind = TypeKind.FOREIGN
            elif node.path.startswith("cpp"): kind = TypeKind.FOREIGN
            self.globals.define(name, IbexType(kind, name))

    def visit(self, node):
        if isinstance(node, funDecl):
            self.visit_function(node)
        elif isinstance(node, letStmt):
            init_type = self.visit_expr(node.initializer)
            self.current_scope.define(node.name, init_type)
        elif isinstance(node, ifStmt):
            self.visit_expr(node.condition)
            self.visit_block(node.then_branch)
            if node.else_branch: self.visit_block(node.else_branch)
        elif isinstance(node, loopStmt):
            if node.iterator:
                self.current_scope = Scope(self.current_scope)
                self.current_scope.define(node.iterator, Primitives.ANY)
                self.visit_expr(node.iterable)
            self.visit_block(node.body)
            if node.iterator:
                self.current_scope = self.current_scope.parent
        elif isinstance(node, returnStmt):
            if node.value: self.visit_expr(node.value)
        elif isinstance(node, (Expression, list)):
            if isinstance(node, list):
                for s in node: self.visit(s)
            else:
                self.visit_expr(node)

    def visit_function(self, node):
        self.current_scope = Scope(self.current_scope)
        for p_name, p_type, is_var in node.params:
            self.current_scope.define(p_name, Primitives.ANY)
        self.visit_block(node.body)
        self.current_scope = self.current_scope.parent

    def visit_block(self, block):
        if not block: return
        for stmt in block:
            self.visit(stmt)

    def visit_expr(self, node):
        if isinstance(node, literal):
            if isinstance(node.value, int): return Primitives.I32
            if isinstance(node.value, float): return Primitives.F64
            if isinstance(node.value, str): return Primitives.STR
            if isinstance(node.value, bool): return Primitives.BOOL
            return Primitives.VOID

        if isinstance(node, identifier):
            res = self.current_scope.resolve(node.name)
            if not res:
                # self.diagnostics.error(f"Undefined identifier: {node.name}", 0, 0) # Needs AST line info
                return Primitives.ANY
            return res[0]

        if isinstance(node, binaryExpr):
            left = self.visit_expr(node.left)
            right = self.visit_expr(node.right)
            return left

        if isinstance(node, callExpr):
            return Primitives.ANY

        return Primitives.ANY
