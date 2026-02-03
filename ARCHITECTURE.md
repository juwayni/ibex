# Ibex Language Architecture

## 1. Compiler Pipeline
The Ibex compiler (`ibxc`) follows a multi-stage lowering pipeline:
1. **Lexer:** Tokenizes source into 26+ keywords and punctuations.
2. **Parser:** Recursive descent parser producing an Abstract Syntax Tree (AST).
3. **Semantic Analyzer:** Performs scope resolution, module indexing, and basic type/ownership checks.
4. **IR Generator:** Lowers AST into a Flat SSA-based Intermediate Representation (IR).
5. **Backends:**
   - **C Backend:** Generates portable C code that links against `libibex`.
   - **C++ Backend:** Generates C++ code for deeper integration with C++ libraries.

## 2. Runtime System (`libibex`)
The runtime is written in C and provides:
- **Memory Management:** Atomic Reference Counting (ARC).
- **Algebraic Effects:** A stack-based effect handler system.
- **FFI Dispatcher:** A dynamic bridge to Python, JVM, C++, C#, Lua, Dart, and R.

## 3. FFI Model
Ibex uses a **Universal Bridge** approach:
- **Python:** Uses `CPython` API for direct orchestration.
- **JVM:** Uses `JNI` to host a JVM and call Java/Kotlin code.
- **C++:** Uses a thin C-compatible wrapper for name-mangled calls.
- **C#/Dart/Lua/R:** Use respective embedded APIs (e.g., `LuaJIT`, `Dart_Invoke`).

## 4. Compilation Targets
Compilation targets are backends. The source language remains identical regardless of whether the target is C, WASM, or Python.

## 5. Project System
Ibex supports multi-file projects where each file is automatically namespaced into a module based on its relative path. `use` statements resolve these modules and establish aliases.
