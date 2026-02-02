#ifndef IBEX_RUNTIME_H
#define IBEX_RUNTIME_H

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdatomic.h>

// --- Memory Management (ARC) ---

typedef struct {
    atomic_int ref_count;
    void (*deallocator)(void*);
} IbexHeader;

#define IBEX_TO_HEADER(obj) ((IbexHeader*)(obj) - 1)
#define IBEX_FROM_HEADER(header) ((void*)((IbexHeader*)(header) + 1))

void* ibex_alloc(size_t size, void (*deallocator)(void*));
void ibex_retain(void* obj);
void ibex_release(void* obj);

// --- Basic Types ---

typedef struct {
    size_t length;
    char data[];
} IbexString;

IbexString* ibex_string_create(const char* s);
IbexString* ibex_string_concat(IbexString* s1, IbexString* s2);

// --- Foreign Function Interface (FFI) ---

typedef void* (*IbexFFIFunc)(int argc, void** args);

void ibex_ffi_init();
void* ibex_ffi_call(const char* module, const char* function, int argc, void** args);

// --- Algebraic Effects (Fiber-based concept) ---

typedef void* (*IbexHandlerFunc)(void* arg);

void ibex_push_handler(const char* op, IbexHandlerFunc h);
void ibex_pop_handler();
void* ibex_perform(const char* op, void* arg);

// --- Built-ins ---

void ibex_print_str(IbexString* s);

#endif
