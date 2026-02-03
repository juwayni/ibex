#ifndef IBEX_RUNTIME_H
#define IBEX_RUNTIME_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
#include <atomic>
using namespace std;
#define ATOMIC_INT atomic<int>
extern "C" {
#else
#include <stdatomic.h>
#define ATOMIC_INT atomic_int
#endif

typedef enum {
    IBEX_TYPE_STRING,
    IBEX_TYPE_FOREIGN,
    IBEX_TYPE_OTHER
} IbexTypeTag;

// --- Memory Management ---
typedef struct {
    ATOMIC_INT ref_count;
    void (*deallocator)(void*);
    IbexTypeTag tag;
} IbexHeader;

#define IBEX_TO_HEADER(obj) ((IbexHeader*)(obj) - 1)
#define IBEX_FROM_HEADER(header) ((void*)((IbexHeader*)(header) + 1))

void* ibex_alloc(size_t size, void (*deallocator)(void*), IbexTypeTag tag);
void ibex_retain(void* obj);
void ibex_release(void* obj);

// --- Built-in Types ---
typedef struct {
    size_t length;
    char data[];
} IbexString;

IbexString* ibex_string_create(const char* s);
IbexString* ibex_string_concat(void* s1, void* s2);
void ibex_print_str(IbexString* s);

// --- FFI ---
void ibex_ffi_init();
void* ibex_ffi_call(const char* module, const char* function, int argc, void** args);

void* ibex_python_call(const char* module, const char* func, int argc, void** args);
void* ibex_jvm_call(const char* cls, const char* method, int argc, void** args);
void* ibex_cpp_call(const char* name, int argc, void** args);
void* ibex_lua_call(const char* module, const char* func, int argc, void** args);
void* ibex_dart_call(const char* module, const char* func, int argc, void** args);
void* ibex_csharp_call(const char* module, const char* func, int argc, void** args);
void* ibex_r_call(const char* module, const char* func, int argc, void** args);

// --- Effects ---
typedef void* (*IbexHandlerFunc)(void*);
void ibex_push_handler(const char* op, IbexHandlerFunc h);
void ibex_pop_handler();
void* ibex_perform(const char* op, void* arg);

#ifdef __cplusplus
}
#endif

#endif
