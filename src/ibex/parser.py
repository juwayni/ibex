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
        is_pub = self.match(TokenType.PUB)
        if self.match(TokenType.FN): return self.function_declaration(is_pub)
        if self.match(TokenType.TYPE): return self.type_declaration(is_pub)
        if self.match(TokenType.EFFECT): return self.effect_declaration()
        if self.match(TokenType.USE): return self.import_declaration()
        return self.statement()

    def type_expr(self):
        if self.match(TokenType.IDENTIFIER, TokenType.NONE):
            return self.previous().value
        raise Exception(f"Expect type name at {self.peek()} (line {self.peek().line})")

    def function_declaration(self, is_pub):
        name = self.consume(TokenType.IDENTIFIER, "Expect function name.").value
        self.consume(TokenType.LPAREN, "Expect '(' after function name.")
        params = []
        if not self.check(TokenType.RPAREN):
            while True:
                param_name = self.consume(TokenType.IDENTIFIER, "Expect parameter name.").value
                self.consume(TokenType.COLON, "Expect ':' after parameter name.")
                param_type = self.type_expr()
                params.append((param_name, param_type))
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RPAREN, "Expect ')' after parameters.")

        return_type = None
        if self.match(TokenType.ARROW):
            return_type = self.type_expr()

        body = []
        while not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.statement())
        self.consume(TokenType.END, "Expect 'end' after function body.")
        return FnDecl(name, params, return_type, body, is_pub)

    def type_declaration(self, is_pub):
        name = self.consume(TokenType.IDENTIFIER, "Expect type name.").value
        fields = None
        variants = None

        if self.match(TokenType.LBRACE):
            fields = []
            while not self.check(TokenType.RBRACE) and not self.is_at_end():
                field_name = self.consume(TokenType.IDENTIFIER, "Expect field name.").value
                self.consume(TokenType.COLON, "Expect ':' after field name.")
                field_type = self.type_expr()
                fields.append((field_name, field_type))
                if not self.match(TokenType.COMMA): pass
            self.consume(TokenType.RBRACE, "Expect '}' after type fields.")
        elif self.match(TokenType.EQ):
            variants = []
            while True:
                variant_name = self.consume(TokenType.IDENTIFIER, "Expect variant name.").value
                v_types = []
                if self.match(TokenType.LPAREN):
                    while True:
                        v_types.append(self.type_expr())
                        if not self.match(TokenType.COMMA): break
                    self.consume(TokenType.RPAREN, "Expect ')' after variant types.")
                variants.append((variant_name, v_types))
                if not self.match(TokenType.PIPE): break

        self.consume(TokenType.END, "Expect 'end' after type declaration.")
        return TypeDecl(name, fields, variants, is_pub)

    def effect_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect effect name.").value
        operations = []
        while not self.check(TokenType.END) and not self.is_at_end():
            self.consume(TokenType.FN, "Expect 'fn' for effect operation.")
            op_name = self.consume(TokenType.IDENTIFIER, "Expect operation name.").value
            self.consume(TokenType.LPAREN, "Expect '(' after operation name.")
            params = []
            if not self.check(TokenType.RPAREN):
                while True:
                    p_name = self.consume(TokenType.IDENTIFIER, "Expect parameter name.").value
                    self.consume(TokenType.COLON, "Expect ':' after parameter name.")
                    p_type = self.type_expr()
                    params.append((p_name, p_type))
                    if not self.match(TokenType.COMMA): break
            self.consume(TokenType.RPAREN, "Expect ')' after parameters.")
            ret_type = None
            if self.match(TokenType.ARROW):
                ret_type = self.type_expr()
            operations.append((op_name, params, ret_type))
        self.consume(TokenType.END, "Expect 'end' after effect declaration.")
        return EffectDecl(name, operations)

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
        if self.match(TokenType.FOR): return self.for_statement()
        if self.match(TokenType.TRY): return self.try_statement()
        if self.match(TokenType.RETURN): return self.return_statement()
        if self.match(TokenType.BREAK): return BreakStmt()
        if self.match(TokenType.CONTINUE): return ContinueStmt()
        return self.expression_statement()

    def let_statement(self):
        is_mut = self.match(TokenType.MUT)
        name = self.consume(TokenType.IDENTIFIER, "Expect variable name.").value
        type_expr = None
        if self.match(TokenType.COLON):
            type_expr = self.type_expr()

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

    def for_statement(self):
        iterator = self.consume(TokenType.IDENTIFIER, "Expect iterator name.").value
        self.consume(TokenType.IN, "Expect 'in' after iterator name.")
        iterable = self.expression()
        body = []
        while not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.statement())
        self.consume(TokenType.END, "Expect 'end' after for loop.")
        return ForStmt(iterator, iterable, body)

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

    def handle_statement(self):
        body = []
        while not self.check(TokenType.MATCH) and not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.statement())

        handlers = []
        if self.match(TokenType.MATCH):
            while not self.check(TokenType.END) and not self.is_at_end():
                op_name = self.consume(TokenType.IDENTIFIER, "Expect operation name.").value
                self.consume(TokenType.LPAREN, "Expect '(' after operation.")
                h_params = []
                if not self.check(TokenType.RPAREN):
                    while True:
                        h_params.append(self.consume(TokenType.IDENTIFIER, "Expect param name.").value)
                        if not self.match(TokenType.COMMA): break
                self.consume(TokenType.RPAREN, "Expect ')' after operation.")
                self.consume(TokenType.ARROW, "Expect '->' after handler.")
                h_body = self.statement()
                handlers.append((op_name, h_params, h_body))

        self.consume(TokenType.END, "Expect 'end' after handle expression.")
        return HandleStmt(body, handlers)

    def try_statement(self):
        body = []
        while not self.check(TokenType.MATCH) and not self.check(TokenType.END) and not self.is_at_end():
            body.append(self.statement())

        catch_arms = []
        if self.match(TokenType.MATCH):
            while not self.check(TokenType.END) and not self.is_at_end():
                pattern = self.expression()
                self.consume(TokenType.ARROW, "Expect '->' after pattern.")
                c_body = self.statement()
                catch_arms.append((pattern, c_body))

        self.consume(TokenType.END, "Expect 'end' after try statement.")
        return TryStmt(body, catch_arms)

    def return_statement(self):
        value = None
        if not self.check(TokenType.END) and not self.check(TokenType.ELSE):
            value = self.expression()
        return ReturnStmt(value)

    def expression_statement(self):
        expr = self.expression()
        return expr

    def expression(self):
        return self.assignment()

    def assignment(self):
        expr = self.logic_or()
        return expr

    def logic_or(self):
        expr = self.logic_and()
        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.logic_and()
            expr = BinaryExpr(expr, operator, right)
        return expr

    def logic_and(self):
        expr = self.equality()
        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.equality()
            expr = BinaryExpr(expr, operator, right)
        return expr

    def equality(self):
        expr = self.comparison()
        while self.match(TokenType.EQEQ, TokenType.NEQ, TokenType.IS):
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
        expr = self.unary()
        while self.match(TokenType.STAR, TokenType.SLASH):
            operator = self.previous()
            right = self.unary()
            expr = BinaryExpr(expr, operator, right)
        return expr

    def unary(self):
        if self.match(TokenType.NOT, TokenType.MINUS):
            operator = self.previous()
            right = self.unary()
            return UnaryExpr(operator, right)
        if self.match(TokenType.PERFORM):
            return self.perform_expression()
        return self.primary()

    def perform_expression(self):
        op_path = []
        op_path.append(self.consume(TokenType.IDENTIFIER, "Expect effect name.").value)
        while self.match(TokenType.DOT):
            op_path.append(self.consume(TokenType.IDENTIFIER, "Expect operation name.").value)

        self.consume(TokenType.LPAREN, "Expect '(' after operation.")
        args = []
        if not self.check(TokenType.RPAREN):
            while True:
                args.append(self.expression())
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RPAREN, "Expect ')' after arguments.")
        return PerformExpr(".".join(op_path), args)

    def primary(self):
        if self.match(TokenType.FALSE): return Literal(False)
        if self.match(TokenType.TRUE): return Literal(True)
        if self.match(TokenType.NONE): return Literal(None)
        if self.match(TokenType.NUMBER, TokenType.STRING):
            return Literal(self.previous().value)

        if self.match(TokenType.MATCH):
            return self.match_expression()

        if self.match(TokenType.HANDLE):
            return self.handle_statement()

        if self.match(TokenType.IDENTIFIER):
            expr = Identifier(self.previous().value)
            while True:
                if self.match(TokenType.DOT):
                    dot_token = self.previous()
                    name = self.consume(TokenType.IDENTIFIER, "Expect property name after '.'.").value
                    expr = BinaryExpr(expr, dot_token, Identifier(name))
                elif self.match(TokenType.LPAREN):
                    expr = self.finish_call(expr)
                elif self.match(TokenType.LBRACE):
                    expr = self.finish_struct_init(expr)
                else:
                    break
            return expr

        if self.match(TokenType.LPAREN):
            expr = self.expression()
            self.consume(TokenType.RPAREN, "Expect ')' after expression.")
            return expr

        if self.match(TokenType.LBRACKET):
            elements = []
            if not self.check(TokenType.RBRACKET):
                while True:
                    elements.append(self.expression())
                    if not self.match(TokenType.COMMA): break
            self.consume(TokenType.RBRACKET, "Expect ']' after list.")
            return ListLiteral(elements)

        raise Exception(f"Expect expression at {self.peek()} (line {self.peek().line})")

    def match_expression(self):
        expr = self.expression()
        arms = []
        while not self.check(TokenType.END) and not self.is_at_end():
            pattern = self.expression()
            self.consume(TokenType.ARROW, "Expect '->' after pattern.")
            body = self.statement()
            arms.append((pattern, body))
        self.consume(TokenType.END, "Expect 'end' after match expression.")
        return MatchExpr(expr, arms)

    def finish_struct_init(self, name_expr):
        fields = {}
        if not self.check(TokenType.RBRACE):
            while True:
                field_name = self.consume(TokenType.IDENTIFIER, "Expect field name.").value
                self.consume(TokenType.COLON, "Expect ':' after field name.")
                value = self.expression()
                fields[field_name] = value
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RBRACE, "Expect '}' after struct init.")
        return CallExpr(name_expr, fields)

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
        raise Exception(f"{message} at {self.peek()} (line {self.peek().line})")
