class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class Statement(ASTNode):
    pass

class Expression(ASTNode):
    pass

class FnDecl(Statement):
    def __init__(self, name, params, return_type, body, is_pub=False):
        self.name = name
        self.params = params
        self.return_type = return_type
        self.body = body
        self.is_pub = is_pub

class TypeDecl(Statement):
    def __init__(self, name, fields=None, variants=None, is_pub=False):
        self.name = name
        self.fields = fields # List of (name, type)
        self.variants = variants # List of (name, [types])
        self.is_pub = is_pub

class EffectDecl(Statement):
    def __init__(self, name, operations):
        self.name = name
        self.operations = operations # List of (name, params, return_type)

class LetStmt(Statement):
    def __init__(self, name, is_mut, type_expr, initializer):
        self.name = name
        self.is_mut = is_mut
        self.type_expr = type_expr
        self.initializer = initializer

class IfStmt(Statement):
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch

class WhileStmt(Statement):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

class ForStmt(Statement):
    def __init__(self, iterator, iterable, body):
        self.iterator = iterator
        self.iterable = iterable
        self.body = body

class MatchExpr(Expression):
    def __init__(self, expr, arms):
        self.expr = expr
        self.arms = arms # List of (pattern, body)

class HandleStmt(Statement):
    def __init__(self, body, handlers):
        self.body = body
        self.handlers = handlers # List of (effect_op, params, body)

class TryStmt(Statement):
    def __init__(self, body, catch_arms):
        self.body = body
        self.catch_arms = catch_arms

class ReturnStmt(Statement):
    def __init__(self, value):
        self.value = value

class BreakStmt(Statement):
    pass

class ContinueStmt(Statement):
    pass

class ImportStmt(Statement):
    def __init__(self, is_foreign, path, alias):
        self.is_foreign = is_foreign
        self.path = path
        self.alias = alias

class BinaryExpr(Expression):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

class UnaryExpr(Expression):
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right

class CallExpr(Expression):
    def __init__(self, callee, args):
        self.callee = callee
        self.args = args

class PerformExpr(Expression):
    def __init__(self, effect_op, args):
        self.effect_op = effect_op
        self.args = args

class Literal(Expression):
    def __init__(self, value):
        self.value = value

class Identifier(Expression):
    def __init__(self, name):
        self.name = name

class ListLiteral(Expression):
    def __init__(self, elements):
        self.elements = elements
