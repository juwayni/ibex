# Ibex Compiler Architecture

## Pipeline
1. **Lexer**: Tokenizes source.
2. **Parser**: Generates AST (single-pass, block-based).
3. **Semantic Analysis**: Type checking and scope resolution.
4. **Foreign Resolver**: Discovers foreign libraries and generates stubs.
5. **Ibex IR**: Target-independent SSA-form representation.
6. **Lowering Dispatcher**: Routes to specific backends (C, WASM, JS, Python).

## FFI Bridge Layer
Provides runtime support for different languages:
- **Python Bridge**: CPython API integration.
- **Rust Bridge**: ABI compatibility layer.
- **C Bridge**: Dynamic loading and header parsing.

## Runtime System
- **Memory Manager**: Ownership tracking and RC.
- **Type Marshaller**: Automatic conversion.
- **Effect Handler**: Stack-based effect management.
