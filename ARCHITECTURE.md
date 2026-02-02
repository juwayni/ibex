# Ibex Compiler Architecture

## Pipeline Overview

1. **Lexer (`lexer.py`)**:
   - Input: Source string.
   - Output: Token stream.
   - Handles: Keywords, identifiers, literals, operators.

2. **Parser (`parser.py`)**:
   - Input: Token stream.
   - Output: Abstract Syntax Tree (AST).
   - Implementation: Recursive descent parser.

3. **AST (`ast.py`)**:
   - Defines the tree nodes for Ibex constructs.

4. **Intermediate Representation (IR) (`ir.py`)**:
   - A lower-level representation closer to the machine but language-agnostic.
   - Uses a Three-Address Code (3AC) or similar flat structure.

5. **Lowering & Codegen (`codegen.py`)**:
   - **C Backend**: The primary lowering target. Generates portable C code.
   - **Adapters**: Special logic for FFI calls.

6. **Runtime Bridge (`runtime.py`)**:
   - Provides the necessary glue for foreign language interoperability at runtime.
   - For Python: Uses `ctypes` or Python's C API.
   - For C: Simple link-time binding.

## Foreign ABI Handler

The ABI Handler is responsible for:
- Mapping Ibex types to Foreign types (e.g., `Ibex String` -> `Python Str` or `char*`).
- Managing ownership transfers (`own` / `borrow`).
- Handling calling conventions.

## Tooling Hooks

- **Formatter**: Built-in `fmt` command using the AST.
- **LSP**: Language Server Protocol support (planned).
