# Ibex: The Universal Host Language (UHL)

Ibex is a programming language designed to orchestrate and safely interoperate with all major programming ecosystems without manual bindings.

## Core Documentation
- [MANIFESTO.md](MANIFESTO.md): The philosophy behind Ibex.
- [SPECIFICATION.md](SPECIFICATION.md): Language grammar and ecosystem identifiers.
- [DESIGN_DOC.md](DESIGN_DOC.md): Ultimate design overview.
- [COMPILATION.md](COMPILATION.md): Understanding what Ibex compiles to.
- [USE_CASES.md](USE_CASES.md): Real-world applications of Ibex.
- [ARCHITECTURE.md](ARCHITECTURE.md): Compiler design.

## Features
- **Zero-Binding FFI**: Direct access to Python, C++, JVM, C#, R, Lua, Dart, C, and Rust.
- **Multi-Target**: Lowers to C, C++, and WASM.
- **Deterministic Memory**: Production-grade ARC.
- **Algebraic Effects**: Unified concurrency model.

## Quick Start
```bash
# Add src to your PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)/src
# Run an example
python3 src/ibxc.py run examples/hello.ibx
```
