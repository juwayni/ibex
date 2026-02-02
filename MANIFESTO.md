# Ibex Manifesto: Usefulness Over Purity

## Philosophy
1. **Productivity beats theoretical safety**: A working program that orchestrates multiple languages is better than a "safe" program that takes weeks to write bindings for.
2. **Clarity beats cleverness**: No complex type gymnastics. Simple, explicit intent.
3. **FFI as a First-Class Citizen**: Importing `numpy` or `opencv` should be as easy as importing a native module.
4. **Everything degrades gracefully**: Use static proofs where possible, fall back to runtime checks when needed.
5. **Orchestration over replacement**: Ibex doesn't replace Rust or Python; it hosts them.

## Non-Negotiable Goals
- **Universal Interoperability**: Zero manual bindings for C, C++, Rust, Python, JS, etc.
- **Multi-Target Compilation**: Lowering to C, WASM, Python, JS, C#.
- **Single-File Spec**: Easy for humans and LLMs to understand.
- **Minimal Keywords**: < 30 fundamental concepts.
- **Explicit > Implicit**: Prefer explicit intent, avoid hidden allocations.

## Primary Use Cases
- AI pipelines (Python + CUDA/C++).
- Data engineering (Rust/C++ engines + high-level orchestration).
- Glue code that doesn't suck.
