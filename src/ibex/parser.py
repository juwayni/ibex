from .lexer import TokenType
from .ast import *

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def parse(self):
        statements = []
        while not self.is_at_end():
            statements.append(self.declaration())
        return Program(statements)

    def declaration(self):
        if self.match(TokenType.FN): return self.function_declaration()
        if self.match(TokenType.USE): return self.import_declaration()
        return self.statement()

    def function_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect function name.").value
        self.consume(TokenType.LPAREN, "Expect '(' after function name.")
        params = []
        if not self.check(TokenType.RPAREN):
            while True:
                param_name = self.consume(TokenType.IDENTIFIER, "Expect parameter name.").value
                self.consume(TokenType.COLON, "Expect ':' after parameter name.")
                param_type = self.consume(TokenType.IDENTIFIER, "Expect parameter type.").value # Simple for now
                params.append((param_name, param_type))
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RPAREN, "Expect ')' after parameters.")

        return_type = None
        if self.match(TokenType.ARROW):
            return_type = self.consume(TokenType.IDENTIFIER, "Expect return type.").value

        body = []
        while not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.statement())
        self.consume(TokenType.END, "Expect 'end' after function body.")
        return FnDecl(name, params, return_type, body)

    def import_declaration(self):
        is_foreign = self.match(TokenType.FOREIGN)
        path = []
        path.append(self.consume(TokenType.IDENTIFIER, "Expect path.").value)
        while self.match(TokenType.DOT):
            path.append(self.consume(TokenType.IDENTIFIER, "Expect path component.").value)

        alias = None
        if self.match(TokenType.AS):
            alias = self.consume(TokenType.IDENTIFIER, "Expect alias.").value

        return ImportStmt(is_foreign, ".".join(path), alias)

    def statement(self):
        if self.match(TokenType.LET): return self.let_statement()
        if self.match(TokenType.IF): return self.if_statement()
        if self.match(TokenType.WHILE): return self.while_statement()
        if self.match(TokenType.RETURN): return self.return_statement()
        return self.expression_statement()

    def let_statement(self):
        is_mut = self.match(TokenType.MUT)
        name = self.consume(TokenType.IDENTIFIER, "Expect variable name.").value
        type_expr = None
        if self.match(TokenType.COLON):
            type_expr = self.consume(TokenType.IDENTIFIER, "Expect type.").value

        self.consume(TokenType.EQ, "Expect '=' after variable name.")
        initializer = self.expression()
        return LetStmt(name, is_mut, type_expr, initializer)

    def while_statement(self):
        condition = self.expression()
        body = []
        while not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.statement())
        self.consume(TokenType.END, "Expect 'end' after while loop.")
        return WhileStmt(condition, body)

    def if_statement(self):
        condition = self.expression()
        then_branch = []
        while not self.check(TokenType.ELSE) and not self.check(TokenType.END) and not self.is_at_end():
            then_branch.append(self.statement())

        else_branch = None
        if self.match(TokenType.ELSE):
            else_branch = []
            while not self.check(TokenType.END) and not self.is_at_end():
                else_branch.append(self.statement())

        self.consume(TokenType.END, "Expect 'end' after if statement.")
        return IfStmt(condition, then_branch, else_branch)

    def return_statement(self):
        value = None
        if not self.check(TokenType.END): # Simplification
            value = self.expression()
        return ReturnStmt(value)

    def expression_statement(self):
        expr = self.expression()
        return expr

    def expression(self):
        return self.assignment()

    def assignment(self):
        expr = self.equality()
        # Assignment handling omitted for brevity in prototype
        return expr

    def equality(self):
        expr = self.comparison()
        while self.match(TokenType.EQEQ, TokenType.NEQ):
            operator = self.previous()
            right = self.comparison()
            expr = BinaryExpr(expr, operator, right)
        return expr

    def comparison(self):
        expr = self.term()
        while self.match(TokenType.GT, TokenType.GTE, TokenType.LT, TokenType.LTE):
            operator = self.previous()
            right = self.term()
            expr = BinaryExpr(expr, operator, right)
        return expr

    def term(self):
        expr = self.factor()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous()
            right = self.factor()
            expr = BinaryExpr(expr, operator, right)
        return expr

    def factor(self):
        expr = self.primary()
        while self.match(TokenType.STAR, TokenType.SLASH):
            operator = self.previous()
            right = self.primary()
            expr = BinaryExpr(expr, operator, right)
        return expr

    def primary(self):
        if self.match(TokenType.FALSE): return Literal(False)
        if self.match(TokenType.TRUE): return Literal(True)
        if self.match(TokenType.NONE): return Literal(None)
        if self.match(TokenType.NUMBER, TokenType.STRING):
            return Literal(self.previous().value)
        if self.match(TokenType.IDENTIFIER):
            expr = Identifier(self.previous().value)
            while True:
                if self.match(TokenType.DOT):
                    dot_token = self.previous()
                    name = self.consume(TokenType.IDENTIFIER, "Expect property name after '.'.").value
                    expr = BinaryExpr(expr, dot_token, Identifier(name)) # Reusing BinaryExpr for simplicity
                elif self.match(TokenType.LPAREN):
                    expr = self.finish_call(expr)
                else:
                    break
            return expr
        if self.match(TokenType.MATCH):
            return self.match_expression()
        if self.match(TokenType.LPAREN):
            expr = self.expression()
            self.consume(TokenType.RPAREN, "Expect ')' after expression.")
            return expr
        raise Exception(f"Expect expression at {self.peek()}")

    def match_expression(self):
        expr = self.expression()
        arms = []
        while not self.check(TokenType.END) and not self.is_at_end():
            pattern = self.expression() # Simplified: pattern is just an expression
            self.consume(TokenType.ARROW, "Expect '->' after pattern.")
            body = self.statement() # Simplified: one statement per arm
            arms.append((pattern, body))
        self.consume(TokenType.END, "Expect 'end' after match expression.")
        return MatchExpr(expr, arms)

    def finish_call(self, callee):
        args = []
        if not self.check(TokenType.RPAREN):
            while True:
                args.append(self.expression())
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RPAREN, "Expect ')' after arguments.")
        return CallExpr(callee, args)

    def match(self, *types):
        for type in types:
            if self.check(type):
                self.advance()
                return True
        return False

    def check(self, type):
        if self.is_at_end(): return False
        return self.peek().type == type

    def advance(self):
        if not self.is_at_end(): self.current += 1
        return self.previous()

    def is_at_end(self):
        return self.peek().type == TokenType.EOF

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def consume(self, type, message):
        if self.check(type): return self.advance()
        raise Exception(f"{message} at {self.peek()}")
