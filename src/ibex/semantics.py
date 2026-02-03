from enum import Enum, auto
from .ast import *
from .tokens import TokenType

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
    MODULE = auto()

class IbexType:
    def __init__(self, kind, name, fields=None, params=None, ret_type=None, inner=None, scope=None):
        self.kind = kind
        self.name = name
        self.fields = fields or {}
        self.params = params or []
        self.ret_type = ret_type
        self.inner = inner
        self.scope = scope # For modules

    def __eq__(self, other):
        if not isinstance(other, IbexType): return False
        if self.kind == TypeKind.ANY or other.kind == TypeKind.ANY: return True
        return self.kind == other.kind and self.name == other.name

    def __repr__(self):
        return f"{self.kind.name}:{self.name}"

class Primitives:
    I32 = IbexType(TypeKind.PRIMITIVE, "i32")
    I64 = IbexType(TypeKind.PRIMITIVE, "i64")
    F64 = IbexType(TypeKind.PRIMITIVE, "f64")
    STR = IbexType(TypeKind.PRIMITIVE, "str")
    BOOL = IbexType(TypeKind.PRIMITIVE, "bool")
    VOID = IbexType(TypeKind.VOID, "void")
    ANY = IbexType(TypeKind.ANY, "any")

class Scope:
    def __init__(self, parent=None, name=None):
        self.symbols = {} # name -> (type, state)
        self.parent = parent
        self.name = name

    def define(self, name, type_info, state="owned"):
        self.symbols[name] = (type_info, state)

    def resolve(self, name):
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.resolve(name)
        return None

class Semantics:
    def __init__(self, program, diagnostics=None):
        self.program = program
        self.diagnostics = diagnostics
        self.globals = Scope(name="global")
        self.current_scope = self.globals
        self.define_builtins()

    def define_builtins(self):
        self.globals.define("print", IbexType(TypeKind.FUNCTION, "print", params=[Primitives.ANY], ret_type=Primitives.VOID))

    def analyze(self):
        self.collect_definitions(self.program.statements, self.globals)
        self.visit(self.program.statements)

    def collect_definitions(self, statements, scope):
        for node in statements:
            if isinstance(node, funDecl):
                params = [Primitives.ANY for _ in node.params]
                scope.define(node.name, IbexType(TypeKind.FUNCTION, node.name, params=params, ret_type=Primitives.ANY))
            elif isinstance(node, typeDecl):
                kind = TypeKind.STRUCT
                scope.define(node.name, IbexType(kind, node.name))
            elif isinstance(node, useStmt):
                name = node.alias or node.path.split(".")[-1]
                kind = TypeKind.FOREIGN
                scope.define(name, IbexType(kind, name))
            elif isinstance(node, modDecl):
                mod_scope = Scope(parent=scope, name=node.name)
                scope.define(node.name, IbexType(TypeKind.MODULE, node.name, scope=mod_scope))
                self.collect_definitions(node.body, mod_scope)

    def visit(self, node):
        if isinstance(node, list):
            for stmt in node: self.visit(stmt)
        elif isinstance(node, funDecl):
            self.visit_function(node)
        elif isinstance(node, letStmt):
            init_type = self.visit_expr(node.initializer)
            self.current_scope.define(node.name, init_type)
        elif isinstance(node, modDecl):
            old_scope = self.current_scope
            mod_info = self.current_scope.resolve(node.name)
            if mod_info:
                self.current_scope = mod_info[0].scope
                self.visit(node.body)
                self.current_scope = old_scope
        elif isinstance(node, ifStmt):
            self.visit_expr(node.condition)
            self.visit(node.then_branch)
            if node.else_branch: self.visit(node.else_branch)
        elif isinstance(node, loopStmt):
            if node.iterator:
                old_scope = self.current_scope
                self.current_scope = Scope(self.current_scope)
                self.current_scope.define(node.iterator, Primitives.ANY)
                self.visit_expr(node.iterable)
                self.visit(node.body)
                self.current_scope = old_scope
            else:
                self.visit(node.body)
        elif isinstance(node, returnStmt):
            if node.value: self.visit_expr(node.value)
        elif isinstance(node, Expression):
            self.visit_expr(node)

    def visit_function(self, node):
        old_scope = self.current_scope
        self.current_scope = Scope(self.current_scope)
        for p_name, p_type, is_var in node.params:
            self.current_scope.define(p_name, Primitives.ANY)
        self.visit(node.body)
        self.current_scope = old_scope

    def visit_expr(self, node):
        if isinstance(node, literal):
            if isinstance(node.value, int): return Primitives.I32
            if isinstance(node.value, float): return Primitives.F64
            if isinstance(node.value, str): return Primitives.STR
            if isinstance(node.value, bool): return Primitives.BOOL
            return Primitives.VOID

        if isinstance(node, identifier):
            res = self.current_scope.resolve(node.name)
            if not res: return Primitives.ANY
            return res[0]

        if isinstance(node, binaryExpr):
            left = self.visit_expr(node.left)
            if node.operator.type == TokenType.DOT:
                # Member access
                if left.kind == TypeKind.MODULE:
                    res = left.scope.resolve(node.right.name)
                    if res: return res[0]
                return Primitives.ANY

            right = self.visit_expr(node.right)
            return left

        if isinstance(node, callExpr):
            self.visit_expr(node.callee)
            for arg in node.args: self.visit_expr(arg)
            return Primitives.ANY

        return Primitives.ANY
