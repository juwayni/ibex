# Ibex Manifesto: The Universal Host Language

## The Vision
Ibex is the glue for the modern polyglot stack. It doesn't replace the engines (C++, JVM, Python); it orchestrates them.

## Universal Interoperability
Ibex allows you to use libraries from:
- **C++**: High-performance engines and legacy codebases.
- **JVM (Java/Kotlin/Scala)**: Enterprise systems and big data pipelines.
- **Python**: ML, AI, and data science ecosystems.
- **C**: Portable baseline and system APIs.
- **Rust**: Memory-safe performance components.

## Non-Goals
- **No JS/TS Replacement**: Ibex focuses on backend, system, and data orchestration. Web frontend is explicitly out of scope for the core language to maintain focus on high-performance FFI and systems integration.

## Philosophy
1. **Productivity Beats Purity**: Get Python, C++, and Java working together in minutes, not weeks.
2. **Orchestration > Replacement**: Don't rewrite it in Ibex; call it from Ibex.
3. **Zero-Binding FFI**: The compiler and runtime handle the ABI complexity.
