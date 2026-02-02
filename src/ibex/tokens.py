import enum

class TokenType(enum.Enum):
    # Keywords (24 Core)
    LET = "let"
    VAR = "var"
    FUN = "fun"
    TYPE = "type"
    USE = "use"
    MOD = "mod"
    IF = "if"
    ELSE = "else"
    MATCH = "match"
    LOOP = "loop"
    RETURN = "return"
    OWN = "own"
    BORROW = "borrow"
    SHARE = "share"
    FOREIGN = "foreign"
    EFFECT = "effect"
    DO = "do"
    HANDLE = "handle"
    TRY = "try"
    PANIC = "panic"
    TARGET = "target"
    INLINE = "inline"
    EXTERN = "extern"
    UNSAFE = "unsafe"

    # Helpers & Literals
    IN = "in"
    AS = "as"
    NOT = "not"
    AND = "and"
    OR = "or"
    TRUE = "true"
    FALSE = "false"
    NIL = "nil"
    ANY = "any"

    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"

    # Operators and Punctuation
    LPAREN = "("
    RPAREN = ")"
    LBRACE = "{"
    RBRACE = "}"
    LBRACKET = "["
    RBRACKET = "]"
    COMMA = ","
    DOT = "."
    COLON = ":"
    ARROW = "->"
    PLUS = "+"
    MINUS = "-"
    STAR = "*"
    SLASH = "/"
    EQ = "="
    EQEQ = "=="
    NEQ = "!="
    LT = "<"
    LTE = "<="
    GT = ">"
    GTE = ">="
    PIPE = "|"
    DOTDOT = ".."

    EOF = "EOF"

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, {self.line}:{self.column})"

KEYWORDS = {t.value: t for t in TokenType if t.name not in ["IDENTIFIER", "NUMBER", "STRING", "EOF", "LPAREN", "RPAREN", "LBRACE", "RBRACE", "LBRACKET", "RBRACKET", "COMMA", "DOT", "COLON", "ARROW", "PLUS", "MINUS", "STAR", "SLASH", "EQ", "EQEQ", "NEQ", "LT", "LTE", "GT", "GTE", "PIPE", "DOTDOT"]}
