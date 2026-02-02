# Ibex Manifesto: Orchestrate Everything, Replace Nothing

## The Problem Space
Modern software requires combining multiple ecosystems (Python for ML, C++ for performance, Rust for safety, etc.). Currently, this requires manual FFI, complex build systems, and painful memory negotiations.

## The Ibex Solution
Ibex is a **Universal Host Language (UHL)** that:
1. Imports foreign libraries as if they were native.
2. Compiles to multiple targets without changing syntax.
3. Makes ownership explicit only where it matters.
4. Provides a single mental model for all operations.
5. Degrades gracefully when static guarantees fail.

## Core Values
1. **Leverage**: Maximize accomplishment per line.
2. **Clarity**: Code should read like intent.
3. **Reach**: Work with everything, everywhere.
4. **Practicality**: Runtime checks beat compile-time gymnastics.
5. **Simplicity**: The whole language fits in your head.
