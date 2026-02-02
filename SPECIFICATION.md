# Ibex Language Specification

## Ecosystem Identifiers
- `python.*`: CPython bridge.
- `jvm.*`: JNI bridge.
- `cpp.*`: C++ ABI handler.
- `cs.*`: .NET CoreCLR/Mono bridge.
- `lua.*`: Lua C API bridge.
- `dart.*`: Dart FFI bridge.
- `c.*`: Standard C ABI.

## Keywords (24 Core)
`let`, `var`, `fun`, `type`, `use`, `mod`, `if`, `else`, `match`, `loop`, `return`, `own`, `borrow`, `share`, `foreign`, `effect`, `do`, `handle`, `try`, `panic`, `target`, `inline`, `extern`, `unsafe`.

## Complete Feature Support
- **Algebraic Effects**: For unified concurrency.
- **Ownership System**: move/copy/borrow semantics.
- **SSA-form IR**: Professional compiler pipeline.
- **Universal FFI**: Zero-binding calls to 7+ ecosystems.
