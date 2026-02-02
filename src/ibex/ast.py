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
    def __init__(self, name, params, return_type, body):
        self.name = name
        self.params = params
        self.return_type = return_type
        self.body = body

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

class MatchExpr(Expression):
    def __init__(self, expr, arms):
        self.expr = expr
        self.arms = arms

class ReturnStmt(Statement):
    def __init__(self, value):
        self.value = value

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

class CallExpr(Expression):
    def __init__(self, callee, args):
        self.callee = callee
        self.args = args

class Literal(Expression):
    def __init__(self, value):
        self.value = value

class Identifier(Expression):
    def __init__(self, name):
        self.name = name
