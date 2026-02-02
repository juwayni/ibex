# Ibex Language Specification

## Keywords (29)
`use`, `fn`, `let`, `mut`, `type`, `if`, `else`, `for`, `in`, `while`, `match`, `return`, `break`, `continue`, `as`, `is`, `pub`, `foreign`, `effect`, `perform`, `handle`, `try`, `panic`, `own`, `borrow`, `end`, `and`, `or`, `not`.

## EBNF Grammar

```ebnf
program      = { statement } ;

statement    = import_stmt
             | fn_decl
             | type_decl
             | let_stmt
             | if_stmt
             | for_stmt
             | while_stmt
             | return_stmt
             | effect_decl
             | handle_stmt
             | expr_stmt ;

import_stmt  = "use" [ "foreign" ] path [ "as" identifier ] ;
path         = identifier { "." identifier } ;

fn_decl      = [ "pub" ] "fn" identifier "(" [ params ] ")" [ "->" type_expr ] block "end" ;
params       = param { "," param } ;
param        = identifier ":" type_expr ;

type_decl    = [ "pub" ] "type" identifier [ "{" { field } "}" | "=" variants ] "end" ;
field        = identifier ":" type_expr ;
variants     = variant { "|" variant } ;
variant      = identifier [ "(" [ types ] ")" ] ;

block        = { statement } ;

if_stmt      = "if" expr block [ "else" block ] "end" ;
for_stmt     = "for" identifier "in" expr block "end" ;
while_stmt   = "while" expr block "end" ;
return_stmt  = "return" [ expr ] ;

let_stmt     = "let" [ "mut" ] identifier [ ":" type_expr ] "=" expr ;

expr_stmt    = expr ;

expr         = assignment ;
assignment   = [ "own" | "borrow" ] identifier "=" expr | logic_or ;
logic_or     = logic_and { "or" logic_and } ;
logic_and    = equality { "and" equality } ;
equality     = comparison [ ( "==" | "!=" | "is" ) comparison ] ;
comparison   = term [ ( "<" | "<=" | ">" | ">=" ) term ] ;
term         = factor { ( "+" | "-" ) factor } ;
factor       = unary { ( "*" | "/" ) unary } ;
unary        = [ "-" | "not" | "perform" ] primary ;
primary      = literal | identifier | "(" expr ")" | call | access | match_expr ;

call         = primary "(" [ args ] ")" ;
args         = expr { "," expr } ;

access       = primary "." identifier ;

match_expr   = "match" expr { match_arm } "end" ;
match_arm    = pattern "->" ( expr | block ) ;

type_expr    = identifier [ "?" ] | "fn" "(" [ types ] ")" "->" type_expr ;
types        = type_expr { "," type_expr } ;

literal      = number | string | "true" | "false" | "none" ;

identifier   = [a-zA-Z_][a-zA-Z0-9_]* ;
```

## Core Concepts

### Universal Interoperability (The `use` statement)
- `use python.numpy as np`: Automatically detects the Python environment and makes `numpy` available.
- `use foreign c.math`: Imports C math functions.
- The compiler generates "Adapters" that handle data conversion and ABI matching.

### Memory & Ownership
- Ibex uses ARC for its own objects.
- When passing to `foreign` functions:
    - `borrow` (default for many): Passes a reference.
    - `own`: Transfers ownership to the foreign runtime.
- Example: `foreign python owns data` (tells Ibex that Python now manages this data's lifecycle).

### Concurrency (Effects)
- Ibex uses Algebraic Effects for concurrency.
- `effect io`: Declares a side effect.
- `perform io.read()`: Triggers the effect.
- `handle ... end`: Captures and handles the effect (allowing for async/await, generators, or multi-threading strategies to be implemented as handlers).
