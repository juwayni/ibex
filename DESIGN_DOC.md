# Ibex Language Design Document (Ultimate Edition)

## I. IDENTITY
**Name:** Ibex
**Tagline:** *"The Universal Host Language"*
**Supported Ecosystems:** Python, C++, JVM, C#, Lua, Dart, C, Rust

---

## II. THE ZERO-BINDING FFI MODEL

### 1. C# (.NET) Interop
Ibex embeds the .NET runtime to call C# methods.
```ibex
use cs.System.Math as CSMath
let val = CSMath.Sqrt(64.0)
```

### 2. Lua Interop
Ibex integrates with the Lua C API for dynamic scripting.
```ibex
use lua.script as l
l.run("print('Hello from Lua')")
```

### 3. Dart Interop
Ibex uses the Dart FFI boundary to communicate with Dart code.
```ibex
use dart.ui.Color as Color
```

---

## III. COMPLETE LANGUAGE FEATURES

### Pattern Matching
Comprehensive `match` statements with structural decomposition.

### Memory Management
Deterministic ARC with `own`, `borrow`, and `share`.

### Project Organization
Full `mod` system for scalable development.
