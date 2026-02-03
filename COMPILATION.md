# Ibex Compilation Strategy

Ibex uses a multi-stage lowering process to achieve universal interoperability.

## 1. Lowering to SSA IR
The AST is first lowered to a flat, Static Single Assignment (SSA) form Intermediate Representation (IR). This IR is language-agnostic and represents the fundamental control flow of Ibex.

## 2. Multi-Target Backends
The IR can be lowered into multiple backends:
- **C Backend:** The primary target. It produces C code that uses a standard ABI and links against `libibex`.
- **WASM Backend:** (Via C or direct IR lowering) Targets browser and edge runtimes.
- **Python/JVM Bridges:** Dynamic bridges in the runtime allow the C/C++ backends to call into these runtimes without manual bindings.

## 3. ABI Handling
Crossing the language boundary is handled by **Automatic ABI Adapters**:
- Ibex types (like `str`) are automatically marshalled to Python `PyObject` or JVM `jstring`.
- Memory ownership is tracked via ARC and handed off to foreign GCs when necessary.

## 4. Build Process
The `ibxc` compiler orchestrates the process:
```bash
ibxc main.ibx -o output.c
gcc output.c -libex -lpython3 -ljvm -o final_binary
```
The final binary contains the Ibex logic, the Ibex runtime, and links against the necessary foreign runtimes.
