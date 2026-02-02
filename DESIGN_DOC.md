# Ibex Language Design Document (Revised)

## I. IDENTITY
**Name:** Ibex
**Tagline:** *"The Universal Host Language"*
**Ecosystems:** Python, C++, JVM, C, Rust

---

## II. THE ZERO-BINDING FFI MODEL

### 1. JVM Interop
Ibex communicates with the JVM using a dynamic JNI bridge.
```ibex
use jvm.java.util.ArrayList as List

fun main() = {
  let list = List()
  list.add("Ibex")
  print(list.get(0))
}
```

### 2. C++ Interop
Ibex handles name mangling and C++ object lifecycles.
```ibex
use cpp.std.vector as Vec

fun main() = {
  let v = Vec<i32>()
  v.push_back(42)
}
```

### 3. Python Interop
First-class Python integration via CPython bridge.
```ibex
use python.numpy as np
let arr = np.array([1, 2, 3])
```

---

## III. COMPILER ARCHITECTURE
- **Front-end**: Lexer, Parser, Semantic Analyzer (Nominal/Structural Types).
- **Middle-end**: SSA-form IR with ownership tracking.
- **Back-end**:
  - **C Backend**: For C, Python, and base interop.
  - **C++ Backend**: For C++ performance and templates.
  - **JVM Bridge**: JNI-based dynamic dispatcher in the runtime.

---

## IV. MEMORY & OWNERSHIP (THE FOUR DOMAINS)
1. **Owned (`own`)**: Ibex manages lifecycle (ARC or RAII).
2. **Borrowed (`borrow`)**: Temporary access, no lifecycle impact.
3. **Shared (`share`)**: Reference counted across boundaries.
4. **Foreign (`foreign`)**: Lifecycle managed by another runtime (JVM GC / Python RC).
