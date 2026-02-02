from .tokens import TokenType, Token, KEYWORDS

class Lexer:
    def __init__(self, source, diagnostics, file_path="<string>"):
        self.source = source
        self.diagnostics = diagnostics
        self.file_path = file_path
        self.tokens = []
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1

    def scan_tokens(self):
        while not self.is_at_end():
            self.start = self.current
            try:
                self.scan_token()
            except Exception as e:
                self.diagnostics.error(str(e), self.line, self.column)
                self.advance()
        self.tokens.append(Token(TokenType.EOF, "", self.line, self.column))
        return self.tokens

    def is_at_end(self):
        return self.current >= len(self.source)

    def scan_token(self):
        c = self.advance()
        if c == '(': self.add_token(TokenType.LPAREN)
        elif c == ')': self.add_token(TokenType.RPAREN)
        elif c == '{': self.add_token(TokenType.LBRACE)
        elif c == '}': self.add_token(TokenType.RBRACE)
        elif c == '[': self.add_token(TokenType.LBRACKET)
        elif c == ']': self.add_token(TokenType.RBRACKET)
        elif c == ',': self.add_token(TokenType.COMMA)
        elif c == '.':
            if self.match('.'): self.add_token(TokenType.DOTDOT)
            else: self.add_token(TokenType.DOT)
        elif c == ':': self.add_token(TokenType.COLON)
        elif c == '+': self.add_token(TokenType.PLUS)
        elif c == '-':
            if self.match('>'): self.add_token(TokenType.ARROW)
            else: self.add_token(TokenType.MINUS)
        elif c == '*': self.add_token(TokenType.STAR)
        elif c == '/':
            if self.match('/'):
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.SLASH)
        elif c == '|': self.add_token(TokenType.PIPE)
        elif c == '!':
            if self.match('='): self.add_token(TokenType.NEQ)
            else: self.diagnostics.error("Unexpected character: !", self.line, self.column)
        elif c == '=':
            if self.match('='): self.add_token(TokenType.EQEQ)
            else: self.add_token(TokenType.EQ)
        elif c == '<':
            if self.match('='): self.add_token(TokenType.LTE)
            else: self.add_token(TokenType.LT)
        elif c == '>':
            if self.match('='): self.add_token(TokenType.GTE)
            else: self.add_token(TokenType.GT)
        elif c in (' ', '\r', '\t'):
            pass
        elif c == '#':
            while self.peek() != '\n' and not self.is_at_end():
                self.advance()
        elif c == '\n':
            self.line += 1
            self.column = 1
        elif c == '"': self.string()
        elif c.isdigit(): self.number()
        elif c.isalpha() or c == '_': self.identifier()
        else:
            self.diagnostics.error(f"Unexpected character: {c}", self.line, self.column)

    def advance(self):
        c = self.source[self.current]
        self.current += 1
        self.column += 1
        return c

    def match(self, expected):
        if self.is_at_end(): return False
        if self.source[self.current] != expected: return False
        self.current += 1
        self.column += 1
        return True

    def peek(self):
        if self.is_at_end(): return '\0'
        return self.source[self.current]

    def add_token(self, type, value=None):
        if value is None:
            value = self.source[self.start:self.current]
        self.tokens.append(Token(type, value, self.line, self.column - (self.current - self.start)))

    def string(self):
        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == '\n':
                self.line += 1
                self.column = 1
            self.advance()

        if self.is_at_end():
            self.diagnostics.error("Unterminated string", self.line, self.column)
            return

        self.advance()
        value = self.source[self.start + 1:self.current - 1]
        self.add_token(TokenType.STRING, value)

    def number(self):
        is_float = False
        while self.peek().isdigit():
            self.advance()

        if self.peek() == '.' and self.source[self.current+1:self.current+2].isdigit():
            is_float = True
            self.advance()
            while self.peek().isdigit():
                self.advance()

        val = self.source[self.start:self.current]
        self.add_token(TokenType.NUMBER, float(val) if is_float else int(val))

    def identifier(self):
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()

        text = self.source[self.start:self.current]
        type = KEYWORDS.get(text, TokenType.IDENTIFIER)
        self.add_token(type)
