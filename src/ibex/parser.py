from .tokens import TokenType
from .ast import *

class Parser:
    def __init__(self, tokens, diagnostics):
        self.tokens = tokens
        self.diagnostics = diagnostics
        self.current = 0

    def parse(self):
        statements = []
        while not self.is_at_end():
            try:
                decl = self.declaration()
                if decl: statements.append(decl)
            except Exception as e:
                self.synchronize()
        return Program(statements)

    def is_at_end(self):
        return self.peek().type == TokenType.EOF

    def peek(self):
        return self.tokens[self.current]

    def peek_next(self):
        if self.current + 1 >= len(self.tokens): return self.tokens[-1]
        return self.tokens[self.current + 1]

    def previous(self):
        return self.tokens[self.current - 1]

    def advance(self):
        if not self.is_at_end(): self.current += 1
        return self.previous()

    def check(self, type):
        if self.is_at_end(): return False
        return self.peek().type == type

    def match(self, *types):
        for type in types:
            if self.check(type):
                self.advance()
                return True
        return False

    def consume(self, type, message):
        if self.check(type): return self.advance()
        self.error_at_current(message)
        raise Exception(message)

    def error_at_current(self, message):
        token = self.peek()
        self.diagnostics.error(message, token.line, token.column)

    def synchronize(self):
        self.advance()
        while not self.is_at_end():
            if self.previous().type == TokenType.EOF: return
            if self.peek().type in [TokenType.FUN, TokenType.LET, TokenType.VAR, TokenType.IF, TokenType.LOOP, TokenType.TYPE, TokenType.USE, TokenType.PIPE, TokenType.RBRACE]:
                return
            self.advance()

    def declaration(self):
        if self.check(TokenType.RBRACE): return None
        if self.match(TokenType.FUN): return self.fun_declaration()
        if self.match(TokenType.TYPE): return self.type_declaration()
        if self.match(TokenType.USE): return self.use_declaration()
        if self.match(TokenType.MOD): return self.mod_declaration()
        if self.match(TokenType.EFFECT): return self.effect_declaration()
        if self.match(TokenType.TARGET): return self.target_declaration()
        return self.statement()

    def target_declaration(self):
        while not self.check(TokenType.LBRACE) and not self.check(TokenType.FUN) and not self.is_at_end():
            self.advance()
        if self.match(TokenType.LBRACE):
            self.block()
        return None

    def fun_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect function name.").value
        self.consume(TokenType.LPAREN, "Expect '(' after function name.")
        params = []
        if not self.check(TokenType.RPAREN):
            while True:
                is_var = self.match(TokenType.VAR)
                p_name = self.consume(TokenType.IDENTIFIER, "Expect parameter name.").value
                self.consume(TokenType.COLON, "Expect ':' after parameter name.")
                p_type = self.type_expr()
                params.append((p_name, p_type, is_var))
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RPAREN, "Expect ')' after parameters.")

        if self.match(TokenType.EFFECT):
            while True:
                self.consume(TokenType.IDENTIFIER, "Expect effect name.")
                if not self.match(TokenType.COMMA): break

        return_type = None
        if self.match(TokenType.ARROW):
            return_type = self.type_expr()

        if self.match(TokenType.EQ):
            body = self.statement()
            if not isinstance(body, list): body = [body]
            return funDecl(name, params, return_type, body)

        self.error_at_current("Expect '=' after function signature.")
        return None

    def type_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect type name.").value
        generics = []
        if self.match(TokenType.LT):
            while True:
                generics.append(self.consume(TokenType.IDENTIFIER, "Expect generic name.").value)
                if not self.match(TokenType.COMMA): break
            self.consume(TokenType.GT, "Expect '>' after generics.")

        if self.match(TokenType.EQ):
            if not self.check(TokenType.LBRACE):
                variants = []
                while True:
                    self.match(TokenType.PIPE)
                    v_name = self.consume(TokenType.IDENTIFIER, "Expect variant name.").value
                    v_types = []
                    if self.match(TokenType.LPAREN):
                        while True:
                            v_types.append(self.type_expr())
                            if not self.match(TokenType.COMMA): break
                        self.consume(TokenType.RPAREN, "Expect ')' after variant types.")
                    variants.append((v_name, v_types))
                    if not self.match(TokenType.PIPE): break
                return typeDecl(name, variants=variants, generics=generics)

        if self.match(TokenType.LBRACE):
            fields = []
            while not self.check(TokenType.RBRACE) and not self.is_at_end():
                f_name = self.consume(TokenType.IDENTIFIER, "Expect field name.").value
                self.consume(TokenType.COLON, "Expect ':' after field name.")
                f_type = self.type_expr()
                fields.append((f_name, f_type))
                if not self.match(TokenType.COMMA): pass
            self.consume(TokenType.RBRACE, "Expect '}' after type fields.")
            return typeDecl(name, fields=fields, generics=generics)

        return typeDecl(name, generics=generics)

    def use_declaration(self):
        is_foreign = self.match(TokenType.FOREIGN)
        path = []
        path.append(self.consume(TokenType.IDENTIFIER, "Expect path.").value)
        while self.match(TokenType.DOT):
            path.append(self.consume(TokenType.IDENTIFIER, "Expect path component.").value)

        alias = None
        if self.match(TokenType.AS):
            alias = self.consume(TokenType.IDENTIFIER, "Expect alias.").value

        if self.match(TokenType.EQ):
            self.consume(TokenType.LBRACE, "Expect '{' for stubs.")
            while not self.check(TokenType.RBRACE) and not self.is_at_end():
                self.declaration()
                if not self.match(TokenType.COMMA): pass
            self.consume(TokenType.RBRACE, "Expect '}' after stubs.")

        return useStmt(".".join(path), alias, is_foreign=is_foreign)

    def mod_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect module name.").value
        if self.match(TokenType.LBRACE):
            body = []
            while not self.check(TokenType.RBRACE) and not self.is_at_end():
                decl = self.declaration()
                if decl: body.append(decl)
            self.consume(TokenType.RBRACE, "Expect '}' after module body.")
            return modDecl(name, body)
        return modDecl(name, [])

    def effect_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect effect name.").value
        if self.match(TokenType.LBRACE):
            operations = []
            while not self.check(TokenType.RBRACE) and not self.is_at_end():
                self.consume(TokenType.FUN, "Expect 'fun' for effect operation.")
                op_name = self.consume(TokenType.IDENTIFIER, "Expect operation name.").value
                self.consume(TokenType.LPAREN, "Expect '(' after operation name.")
                while not self.is_at_end() and not self.check(TokenType.RPAREN): self.advance()
                self.consume(TokenType.RPAREN, "Expect ')'.")
                if self.match(TokenType.ARROW): self.type_expr()
                operations.append(op_name)
            self.consume(TokenType.RBRACE, "Expect '}' after effect declaration.")
            return effectDecl(name, operations)
        return effectDecl(name, [])

    def type_expr(self):
        if self.match(TokenType.IDENTIFIER, TokenType.NIL, TokenType.ANY):
            res = self.previous().value
            while self.match(TokenType.DOT):
                res += "." + self.consume(TokenType.IDENTIFIER, "Expect type part.").value
            return res
        if self.match(TokenType.LBRACKET):
            inner = self.type_expr()
            self.consume(TokenType.RBRACKET, "Expect ']' after array type.")
            return f"[{inner}]"
        return "any"

    def statement(self):
        if self.check(TokenType.RBRACE): return None
        if self.match(TokenType.LET): return self.let_statement(is_var=False)
        if self.match(TokenType.VAR): return self.let_statement(is_var=True)
        if self.match(TokenType.IF): return self.if_statement()
        if self.match(TokenType.LOOP): return self.loop_statement()
        if self.match(TokenType.RETURN): return self.return_statement()
        if self.match(TokenType.BREAK): return breakStmt()
        if self.match(TokenType.CONTINUE): return continueStmt()
        if self.match(TokenType.LBRACE): return self.block()
        return self.expression_statement()

    def let_statement(self, is_var):
        name = self.consume(TokenType.IDENTIFIER, "Expect variable name.").value
        type_expr = None
        if self.match(TokenType.COLON):
            type_expr = self.type_expr()

        self.consume(TokenType.EQ, "Expect '=' after variable name.")
        initializer = self.expression()
        return letStmt(name, type_expr, initializer, is_var=is_var)

    def if_statement(self):
        condition = self.expression()
        then_branch = self.statement()
        if not isinstance(then_branch, list): then_branch = [then_branch]

        else_branch = None
        if self.match(TokenType.ELSE):
            else_branch = self.statement()
            if not isinstance(else_branch, list): else_branch = [else_branch]

        return ifStmt(condition, then_branch, else_branch)

    def loop_statement(self):
        iterator = None
        iterable = None
        if self.check(TokenType.IDENTIFIER) and self.peek_next().type == TokenType.IN:
            iterator = self.advance().value
            self.consume(TokenType.IN, "Expect 'in'.")
            iterable = self.expression()

        body = self.statement()
        if not isinstance(body, list): body = [body]
        return loopStmt(iterator, iterable, body)

    def return_statement(self):
        value = None
        if not self.check(TokenType.RBRACE) and not self.is_at_end() and not self.check(TokenType.PIPE):
            value = self.expression()
        return returnStmt(value)

    def block(self):
        statements = []
        while not self.check(TokenType.RBRACE) and not self.is_at_end():
            start_pos = self.current
            decl = self.declaration()
            if decl:
                statements.append(decl)
            elif self.current == start_pos:
                self.advance()
        self.consume(TokenType.RBRACE, "Expect '}' after block.")
        return statements

    def expression_statement(self):
        expr = self.expression()
        return expr

    def expression(self):
        return self.assignment()

    def assignment(self):
        expr = self.logic_or()
        if self.match(TokenType.EQ):
            operator = self.previous()
            right = self.assignment()
            return binaryExpr(expr, operator, right)
        return expr

    def logic_or(self):
        expr = self.logic_and()
        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.logic_and()
            expr = binaryExpr(expr, operator, right)
        return expr

    def logic_and(self):
        expr = self.equality()
        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.equality()
            expr = binaryExpr(expr, operator, right)
        return expr

    def equality(self):
        expr = self.comparison()
        while self.match(TokenType.EQEQ, TokenType.NEQ):
            operator = self.previous()
            right = self.comparison()
            expr = binaryExpr(expr, operator, right)
        return expr

    def comparison(self):
        expr = self.term()
        while self.match(TokenType.GT, TokenType.GTE, TokenType.LT, TokenType.LTE, TokenType.DOTDOT):
            operator = self.previous()
            right = self.term()
            expr = binaryExpr(expr, operator, right)
        return expr

    def term(self):
        expr = self.factor()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous()
            right = self.factor()
            expr = binaryExpr(expr, operator, right)
        return expr

    def factor(self):
        expr = self.unary()
        while self.match(TokenType.STAR, TokenType.SLASH):
            operator = self.previous()
            right = self.unary()
            expr = binaryExpr(expr, operator, right)
        return expr

    def unary(self):
        if self.match(TokenType.NOT, TokenType.MINUS, TokenType.OWN, TokenType.BORROW, TokenType.SHARE, TokenType.FOREIGN):
            operator = self.previous()
            right = self.unary()
            return unaryExpr(operator, right)
        return self.primary()

    def primary(self):
        if self.match(TokenType.FALSE): return literal(False)
        if self.match(TokenType.TRUE): return literal(True)
        if self.match(TokenType.NIL): return literal(None)
        if self.match(TokenType.NUMBER, TokenType.STRING):
            return literal(self.previous().value)

        if self.match(TokenType.MATCH):
            return self.match_expression()

        if self.match(TokenType.LBRACE):
            return self.finish_struct_init(None)

        if self.match(TokenType.DO):
            is_parallel = False
            if self.check(TokenType.IDENTIFIER) and self.peek().value == "parallel":
                 self.advance()
                 is_parallel = True
            body = self.statement()
            if not isinstance(body, list): body = [body]
            return doExpr(body, is_parallel=is_parallel)

        if self.match(TokenType.HANDLE):
            body = self.statement()
            if not isinstance(body, list): body = [body]
            self.consume(TokenType.MATCH, "Expect 'match' after handle body.")
            self.consume(TokenType.LBRACE, "Expect '{' after match.")
            handlers = []
            while not self.check(TokenType.RBRACE) and not self.is_at_end():
                self.match(TokenType.PIPE)
                op_name = self.consume(TokenType.IDENTIFIER, "Expect op name.").value
                self.consume(TokenType.LPAREN, "Expect '(' after op.")
                arg_names = []
                while not self.is_at_end() and not self.check(TokenType.RPAREN):
                    arg_names.append(self.consume(TokenType.IDENTIFIER, "Expect arg name.").value)
                    if not self.match(TokenType.COMMA): break
                self.consume(TokenType.RPAREN, "Expect ')'.")
                self.consume(TokenType.ARROW, "Expect '->' after handler.")
                h_body = self.statement()
                handlers.append((op_name, arg_names, h_body))
            self.consume(TokenType.RBRACE, "Expect '}' after handlers.")
            return handleExpr(body, handlers)

        if self.match(TokenType.RESUME):
            self.consume(TokenType.LPAREN, "Expect '(' after resume.")
            args = []
            if not self.check(TokenType.RPAREN):
                while True:
                    args.append(self.expression())
                    if not self.match(TokenType.COMMA): break
            self.consume(TokenType.RPAREN, "Expect ')'.")
            return callExpr(identifier("resume"), args)

        if self.match(TokenType.IDENTIFIER):
            expr = identifier(self.previous().value)
            while True:
                if self.match(TokenType.DOT):
                    dot_token = self.previous()
                    name = self.consume(TokenType.IDENTIFIER, "Expect property name after '.'.").value
                    expr = binaryExpr(expr, dot_token, identifier(name))
                elif self.match(TokenType.LPAREN):
                    expr = self.finish_call(expr)
                elif self.check(TokenType.LBRACE):
                    if self.peek_next().type == TokenType.PIPE:
                         break
                    self.advance() # Consume {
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
            return listLiteral(elements)

        if self.match(TokenType.TRY):
            return tryExpr(self.expression())

        return None

    def match_expression(self):
        expr = self.expression()
        self.consume(TokenType.LBRACE, "Expect '{' after match expression.")
        arms = []
        while not self.check(TokenType.RBRACE) and not self.is_at_end():
            self.match(TokenType.PIPE)
            pattern = self.expression()
            self.consume(TokenType.ARROW, "Expect '->' after pattern.")
            body = self.statement()
            arms.append((pattern, body))
        self.consume(TokenType.RBRACE, "Expect '}' after match expression.")
        return matchExpr(expr, arms)

    def finish_struct_init(self, name_expr):
        pairs = {}
        if not self.check(TokenType.RBRACE):
            while True:
                if self.check(TokenType.PIPE): break
                key = self.expression()
                if self.match(TokenType.COLON):
                    val = self.expression()
                    pairs[key] = val
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RBRACE, "Expect '}' after struct init.")
        return mapLiteral(pairs)

    def finish_call(self, callee):
        args = []
        if not self.check(TokenType.RPAREN):
            while True:
                args.append(self.expression())
                if not self.match(TokenType.COMMA): break
        self.consume(TokenType.RPAREN, "Expect ')' after arguments.")
        return callExpr(callee, args)
