class Node: pass
class Program(Node):
    def __init__(self, statements): self.statements = statements
class Expression(Node): pass

class literal(Expression):
    def __init__(self, value): self.value = value
class identifier(Expression):
    def __init__(self, name): self.name = name
class binaryExpr(Expression):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right
class unaryExpr(Expression):
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right
class callExpr(Expression):
    def __init__(self, callee, args):
        self.callee = callee
        self.args = args
class listLiteral(Expression):
    def __init__(self, elements): self.elements = elements
class mapLiteral(Expression):
    def __init__(self, pairs): self.pairs = pairs

class funDecl(Node):
    def __init__(self, name, params, return_type, body):
        self.name = name
        self.params = params # list of (name, type, is_var)
        self.return_type = return_type
        self.body = body

class typeDecl(Node):
    def __init__(self, name, fields=None, variants=None, generics=None):
        self.name = name
        self.fields = fields
        self.variants = variants
        self.generics = generics

class letStmt(Node):
    def __init__(self, name, type_expr, initializer, is_var=False):
        self.name = name
        self.type_expr = type_expr
        self.initializer = initializer
        self.is_var = is_var

class ifStmt(Node):
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch

class loopStmt(Node):
    def __init__(self, iterator, iterable, body):
        self.iterator = iterator
        self.iterable = iterable
        self.body = body

class returnStmt(Node):
    def __init__(self, value): self.value = value

class breakStmt(Node): pass
class continueStmt(Node): pass

class useStmt(Node):
    def __init__(self, path, alias, is_foreign=False):
        self.path = path
        self.alias = alias
        self.is_foreign = is_foreign

class modDecl(Node):
    def __init__(self, name, body):
        self.name = name
        self.body = body

class effectDecl(Node):
    def __init__(self, name, operations):
        self.name = name
        self.operations = operations

class doExpr(Expression):
    def __init__(self, body, is_parallel=False):
        self.body = body
        self.is_parallel = is_parallel

class handleExpr(Expression):
    def __init__(self, body, handlers):
        self.body = body
        self.handlers = handlers

class matchExpr(Expression):
    def __init__(self, expr, arms):
        self.expr = expr
        self.arms = arms

class tryExpr(Expression):
    def __init__(self, expr): self.expr = expr
