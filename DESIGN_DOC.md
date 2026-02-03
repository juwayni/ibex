# Ibex Design Document

## Language Overview
Ibex is a Universal Host Language (UHL) designed for orchestration and composition across programming ecosystems.

## Core Keywords (26)
`let`, `var`, `fun`, `type`, `use`, `mod`, `if`, `else`, `match`, `loop`, `return`, `break`, `continue`, `own`, `borrow`, `share`, `foreign`, `effect`, `do`, `handle`, `try`, `panic`, `target`, `inline`, `extern`, `unsafe`.

## Key Features
- **Zero-Binding FFI:** Import Python, JVM, or C++ libraries directly.
- **Algebraic Effects:** Unified concurrency and IO model using `effect` and `handle`.
- **Multi-Memory Model:** Handles ARC, GC, and Foreign-managed memory boundaries.
- **SSA-form IR:** Lowering to IR enables optimizations and multi-target support.

## Memory & Ownership
Ibex uses `own`, `borrow`, and `share` qualifiers primarily when crossing language boundaries to specify how memory should be handled by the automatic adapters.

## Concurrency
Expressed as effects. The runtime chooses the best model (threads, fibers, or async) based on the target and effect handlers.

## Example
```ibx
use python.numpy as np
use jvm.java.lang.Math as jmath

fun main() = {
  let arr = np.array([1, 2, 3])
  let res = jmath.sqrt(16.0)
  print(res)
}
```
