#ifndef IBEX_RUNTIME_H
#define IBEX_RUNTIME_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>

// Ibex String utilities
static inline char* ibex_str_concat(const char* s1, const char* s2) {
    if (!s1 || !s2) return NULL;
    char* res = (char*)malloc(strlen(s1) + strlen(s2) + 1);
    if (!res) return NULL;
    strcpy(res, s1);
    strcat(res, s2);
    return res;
}

// Basic print
static inline void ibex_print_str(const char* s) {
    if (s) printf("%s\n", s);
}

// FFI Bridge
typedef void* (*IbexFFIFunc)(int argc, void** args);

static inline void* ibex_ffi_call(const char* module, const char* function, int argc, void** args) {
    printf("[FFI] Calling %s.%s with %d args\n", module, function, argc);
    // Real implementation would use dlopen/dlsym or language-specific runtime hooks
    return NULL;
}

// Algebraic Effects
typedef void* (*IbexHandlerFunc)(void* arg);
typedef struct {
    const char* op_name;
    IbexHandlerFunc handler;
} IbexHandler;

static IbexHandler ibex_handler_stack[100];
static int ibex_handler_top = -1;

static inline void ibex_push_handler(const char* op, IbexHandlerFunc h) {
    if (ibex_handler_top < 99) {
        ibex_handler_top++;
        ibex_handler_stack[ibex_handler_top].op_name = op;
        ibex_handler_stack[ibex_handler_top].handler = h;
    }
}

static inline void ibex_pop_handler() {
    if (ibex_handler_top >= 0) ibex_handler_top--;
}

static inline void* ibex_perform(const char* op, void* arg) {
    for (int i = ibex_handler_top; i >= 0; i--) {
        if (strcmp(ibex_handler_stack[i].op_name, op) == 0) {
            return ibex_handler_stack[i].handler(arg);
        }
    }
    return NULL;
}

#endif
