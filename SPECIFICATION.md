# Ibex Language Specification

## Keywords (24 Core + Helpers)
`let`, `var`, `fun`, `type`, `use`, `mod`, `if`, `else`, `match`, `loop`, `return`, `own`, `borrow`, `share`, `foreign`, `effect`, `do`, `handle`, `try`, `panic`, `target`, `inline`, `extern`, `unsafe`.
Helpers: `in`, `not`, `and`, `or`.

## Types
- **Primitives**: `i8`, `i16`, `i32`, `i64`, `u8`, `u16`, `u32`, `u64`, `f32`, `f64`, `bool`, `char`, `str`, `bytes`.
- **Special**: `never`, `any`, `nil`.
- **Algebraic Data Types**:
  ```ibex
  type Result<T, E> = | Ok(T) | Err(E)
  type Point = { x: f64, y: f64 }
  ```

## Syntax
- **Functions**: `fun name(params) -> Type = body`
- **Blocks**: Uses `{` and `}`.
- **Loops**: Unified `loop` construct.
  - `loop i in 0..10 { ... }`
  - `loop { ... }`
- **FFI**: `use lang.module as alias`.

## Memory Model
- **Native**: Value semantics by default, ARC for large/shared types.
- **Reference Counted**: `share` keyword.
- **Foreign-Managed**: `foreign` keyword.
- **Ownership**: `own` and `borrow`.

## Concurrency
- **Algebraic Effects**: `effect`, `do`, `handle`.
- **Parallelism**: `do parallel { ... }`.
