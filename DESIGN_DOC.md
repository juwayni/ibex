# Ibex Language Design Document

## I. LANGUAGE IDENTITY

**Name:** Ibex
**Tagline:** *"The Universal Host Language"*
**Philosophy:** Orchestrate everything, replace nothing.

---

## II. DESIGN MANIFESTO

Ibex exists to solve **one problem**: the friction of combining code from different ecosystems.

### The Problem Space

Modern software requires:
- Python for ML/AI
- C/C++ for performance
- Rust for safety-critical components
- JavaScript for web interfaces
- C# for enterprise integrations

Today, connecting these requires:
- Manual FFI bindings
- Build system gymnastics
- Memory ownership negotiations
- Type marshalling code
- Error conversion layers

**This is unacceptable.**

### The Ibex Solution

Ibex is a **coordination language** that:

1. **Imports foreign libraries as if they were native**
2. **Compiles to multiple targets without changing syntax**
3. **Makes ownership explicit only where it matters**
4. **Provides a single mental model for all operations**
5. **Degrades gracefully when static guarantees fail**

### Core Values (Priority Order)

1. **Leverage** - Maximize what you can accomplish per line
2. **Clarity** - Code should read like intent
3. **Reach** - Work with everything, everywhere
4. **Practicality** - Runtime checks beat compile-time gymnastics
5. **Simplicity** - The whole language fits in your head

---

## III. KEYWORD LIST (24 TOTAL)

### Declaration & Definition (6)
- `let` - immutable binding
- `var` - mutable binding
- `fun` - function definition
- `type` - type definition (replaces struct/class/enum/interface)
- `use` - import/foreign library loading
- `mod` - module definition

### Control Flow (5)
- `if` / `else`
- `match` - pattern matching
- `loop` - unified loop construct
- `return`

### Ownership & Memory (4)
- `own` - takes ownership
- `borrow` - temporary reference
- `share` - shared reference (RC/GC)
- `foreign` - foreign-managed memory

### Effects & Concurrency (3)
- `effect` - effect declaration
- `do` - effect application block
- `handle` - effect handler

### Error Handling (2)
- `try` - error-capable expression
- `panic` - explicit failure

### Target & Compilation (4)
- `target` - compilation target hint
- `inline` - inlining hint
- `extern` - external linkage
- `unsafe` - unsafe operations block

---

## IV. TYPE SYSTEM

### Core Principles

1. **Static by default, dynamic when needed**
2. **Structural for foreign types, nominal for native**
3. **Explicit nullability**
4. **Algebraic data types**
5. **Gradual typing support**

### Primitive Types

```
// Integers
i8 i16 i32 i64 i128
u8 u16 u32 u64 u128

// Floats
f32 f64

// Others
bool
char
str      // UTF-8 string
bytes    // byte array

// Special
never    // non-returning
any      // dynamic type
nil      // explicit null
```

### Type Declaration Syntax

```
// Sum type (enum/union)
type Result<T, E> =
  | Ok(T)
  | Err(E)

// Product type (struct)
type Point = {
  x: f64
  y: f64
}

// Named tuple
type RGB = (u8, u8, u8)

// Interface/trait
type Drawable = {
  draw: fun(self) -> ()
  bounds: fun(self) -> Rect
}

// Foreign type (structural)
foreign type NumpyArray from python = {
  shape: (i64...)
  dtype: str
  data: bytes
}
```

### Type Modifiers

```
T?           // nullable
T!           // non-null assertion
own T        // owned value
borrow T     // borrowed reference
share T      // shared reference (RC)
foreign T    // foreign-managed
```

### Generics

```
fun map<T, U>(items: [T], f: fun(T) -> U) -> [U] = {
  // implementation
}

type Container<T> = {
  value: T
  get: fun(self) -> T
  set: fun(var self, value: T) -> ()
}
```

---

## V. MEMORY & OWNERSHIP MODEL

### Four Memory Domains

Ibex recognizes that memory has **different owners** and handles each explicitly:

#### 1. Native Memory (Ibex-managed)

```
// Default: value semantics
let point = Point { x: 1.0, y: 2.0 }

// Explicit ownership transfer
fun take_ownership(own data: Buffer) = {
  // data is moved here, caller can't use it
}

// Explicit borrowing
fun read_data(borrow data: Buffer) = {
  // read-only view, no ownership transfer
}

// Mutable borrowing
fun modify_data(borrow var data: Buffer) = {
  // can modify, but doesn't own
}
```

#### 2. Reference Counted

```
// Shared ownership
let shared_data = share new_buffer()

fun process(share data: Buffer) = {
  // reference count increments automatically
}
```

#### 3. Garbage Collected (for target languages)

```
target js | python

let data = [1, 2, 3]  // uses target's GC
```

#### 4. Foreign-Managed

```
// Memory owned by foreign runtime
foreign python owns model
foreign c borrows image_data

use python.numpy as np

let arr = np.array([1, 2, 3])
// arr is foreign python owns, Ibex doesn't free it
```

### Ownership Rules

1. **Default is value semantics** (copy on assignment)
2. **Large types are automatically shared** (transparent RC)
3. **Foreign data has explicit ownership annotations**
4. **Crossing boundaries requires explicit declaration**

### Memory Safety Strategy

**Three-tier approach:**

1. **Static guarantees** where provable
2. **Runtime checks** where static analysis fails
3. **Explicit unsafe** for raw pointers

```
// Safe by default
let x = [1, 2, 3]
let y = x[0]  // bounds check

// Unsafe opt-in
unsafe {
  let ptr = x.as_ptr()
  let val = *ptr  // no bounds check
}
```

---

## VI. FFI MODEL (CORE FEATURE)

### The Zero-Binding Foreign Function Interface

#### Design Goal

```
use python.numpy as np
use c.opencv as cv
use rust.serde_json as json

// Just works. No bindings. No glue code.
```

### How It Works

#### 1. Foreign Library Declaration

```
// Automatic discovery
use python.sklearn.ensemble as sklearn

// With explicit type hints
use c.libcurl = {
  curl_easy_init: fun() -> foreign CurlHandle?
  curl_easy_setopt: fun(foreign CurlHandle, i32, any) -> i32
  curl_easy_perform: fun(foreign CurlHandle) -> i32
}

// Rust crate
use rust.regex as re = {
  Regex::new: fun(str) -> Result<foreign Regex, str>
}
```

#### 2. Automatic Adapter Generation

The compiler generates adapters that:

- **Marshal types** between Ibex and foreign ABIs
- **Convert errors** to Ibex Result types
- **Track ownership** across boundaries
- **Handle memory** according to declared rules

#### 3. Type Mapping

```
// Automatic mappings
Ibex str      <-> Python str / C char* / Rust String
Ibex [T]      <-> Python list / C T* / Rust Vec<T>
Ibex {k: v}   <-> Python dict / C struct / Rust HashMap

// Custom mappings
foreign type TensorFlow.Tensor = {
  shape: [i64]
  dtype: str
  numpy: fun(self) -> python.numpy.Array
}
```

#### 4. Ownership Across Boundaries

```
use python.torch as torch
use c.cuda as cuda

// Python owns the tensor
foreign python owns tensor
let tensor = torch.randn([3, 3])

// Pass to C (borrow only)
foreign c borrows data
cuda.process(tensor.data_ptr())

// Convert ownership
own let native_copy = tensor.to_native()
```

#### 5. Error Conversion

```
use python.requests as requests

// Python exceptions become Results
let response = try requests.get("https://api.example.com")?
// Result<python.requests.Response, python.Exception>

match response {
  | Ok(r) -> process(r)
  | Err(e) -> handle_error(e)
}
```

### FFI Runtime Bridge

Each foreign runtime has a **bridge module**:

```
// Conceptual structure
ffi/
  python/
    - bridge.c       // CPython C API integration
    - marshal.ibex   // Type conversion rules
    - memory.ibex    // Ownership tracking

  rust/
    - bridge.rs      // Rust FFI integration
    - abi.ibex       // ABI compatibility layer

  c/
    - bridge.c       // Dynamic loading
    - headers.ibex   // Header parser
```

---

## VII. COMPILATION & LOWERING STRATEGY

### Compilation Pipeline

```
Source Code (.ibx)
    ↓
[Lexer] → Tokens
    ↓
[Parser] → AST (Abstract Syntax Tree)
    ↓
[Semantic Analysis] → Typed AST
    ↓
[Foreign Resolver] → Resolved foreign imports
    ↓
[IR Generation] → Ibex IR (language-owned)
    ↓
[Optimization Passes] → Optimized IR
    ↓
[Lowering] → Target-specific output
    ↓
    ├→ C code
    ├→ C++ code
    ├→ LLVM IR
    ├→ WASM
    ├→ JavaScript
    ├→ Python bridge
    └→ C# code
```

---

## VIII. CONCURRENCY MODEL

### Unified Effect System

Instead of separate async/await/thread primitives, Ibex uses **effects**:

```
// Effect declarations
effect io         // I/O operations
effect cpu        // CPU-bound work
effect parallel   // Explicit parallelism
effect unsafe     // Unsafe operations
```

### Effect Usage

```
// Function declares required effects
fun fetch_data(url: str) -> str
  effect io = {
  // implementation
}

// Compose effects
fun process_urls(urls: [str]) -> [str]
  effect io, parallel = {

  do parallel {
    urls.map(fetch_data)
  }
}
```

---

## IX. ERROR HANDLING

### No Exceptions by Default

```
// Errors are values
type Result<T, E> =
  | Ok(T)
  | Err(E)

fun parse_int(s: str) -> Result<i32, str> = {
  // returns Result, never throws
}
```

---

## X. SYNTAX EXAMPLES

### Basic Syntax

```
// Variables
let x = 42              // immutable
var count = 0           // mutable

// Functions
fun add(a: i32, b: i32) -> i32 = a + b

fun greet(name: str) -> str = {
  "Hello, " + name
}

// Types
type Point = {
  x: f64
  y: f64
}

type Color =
  | Red
  | Green
  | Blue
  | RGB(u8, u8, u8)

// Pattern matching
fun describe_color(c: Color) -> str = {
  match c {
    | Red -> "red"
    | Green -> "green"
    | Blue -> "blue"
    | RGB(r, g, b) -> "rgb({r}, {g}, {b})"
  }
}
```

---

## XI. COMPLETE MULTI-LANGUAGE EXAMPLE

(Refer to ml_pipeline.ibx in examples/)

---

## XII. COMPILER ARCHITECTURE

(Detailed in ARCHITECTURE.md)

---

## XIII. NON-GOALS

(Refer to DESIGN_DOC.md in root for full list)

---

## XIV. FUTURE ROADMAP

(Refer to DESIGN_DOC.md in root for full list)

---

## XV. CONCLUSION

Ibex: Orchestrate everything, replace nothing.
