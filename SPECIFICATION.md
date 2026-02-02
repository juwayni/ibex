# Ibex Language Specification

## Core Principles
Ibex is a Universal Host Language (UHL) for multi-ecosystem orchestration.

## Keywords (24 Core)
`let`, `var`, `fun`, `type`, `use`, `mod`, `if`, `else`, `match`, `loop`, `return`, `own`, `borrow`, `share`, `foreign`, `effect`, `do`, `handle`, `try`, `panic`, `target`, `inline`, `extern`, `unsafe`.

## Ecosystem Identifiers
- `python.*`: Calls Python runtime.
- `jvm.*`: Calls JVM via JNI bridge.
- `cpp.*`: Calls C++ via name-mangled ABI handler.
- `c.*`: Calls C via standard ABI.

## Memory Domains
1. **Native**: Value semantics, ARC for large objects.
2. **JVM**: Garbage collected; Ibex holds `GlobalRef` for foreign objects.
3. **C++**: Destructor-based; Ibex respects RAII when `own` is used.
4. **Python**: Reference counted; Ibex handles `PyObject` inc/dec.

## Concurrency
- Algebraic effects for unified async/sync orchestration.
- `do parallel` for multi-threaded/multi-runtime execution.
