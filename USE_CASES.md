# Ibex Use Cases

Ibex is optimized for the following scenarios:

## 1. AI & ML Orchestration
Directly use Python's PyTorch or NumPy for heavy lifting while orchestrating the pipeline with Ibex's safe concurrency and C++ integration.
```ibx
use python.torch
use cpp.tensor_op
```

## 2. Cross-Platform Glue Code
Replace brittle shell scripts or complex C++/Python bindings with a single Ibex file that coordinates between JVM backend, C++ engine, and Python data science tools.

## 3. High-Performance Build Systems
Ibex can host logic for build systems where different parts of the build need to interact with different language runtimes (e.g., calling a Java-based obfuscator and a C++ compiler).

## 4. Edge & WASM Computing
Since Ibex lowers to C and WASM, it can be used to write high-level logic that runs on the edge while still being able to call into existing C/C++ libraries.

## 5. Modern Systems Integration
Glue code for microservices where some services are legacy C++ and others are modern Python/JVM, allowing for a unified orchestration layer.
