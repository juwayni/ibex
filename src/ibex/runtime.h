#ifndef IBEX_RUNTIME_H
#define IBEX_RUNTIME_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

// Ibex String utilities
static inline char* ibex_str_concat(const char* s1, const char* s2) {
    char* res = malloc(strlen(s1) + strlen(s2) + 1);
    strcpy(res, s1);
    strcat(res, s2);
    return res;
}

// Basic print
static inline void ibex_print_str(const char* s) {
    printf("%s\n", s);
}

static inline void ibex_print_int(int i) {
    printf("%d\n", i);
}

// FFI Placeholder for Python
typedef void* IbexForeignModule;
static inline IbexForeignModule ibex_load_python(const char* name) {
    // Placeholder for actual Python initialization and import
    return NULL;
}

// Algebraic Effects Support (Minimal)
typedef void* (*IbexHandlerFunc)(void* arg);
typedef struct {
    const char* op_name;
    IbexHandlerFunc handler;
} IbexHandler;

static IbexHandler ibex_handler_stack[100];
static int ibex_handler_top = -1;

static inline void ibex_push_handler(const char* op, IbexHandlerFunc h) {
    ibex_handler_top++;
    ibex_handler_stack[ibex_handler_top].op_name = op;
    ibex_handler_stack[ibex_handler_top].handler = h;
}

static inline void ibex_pop_handler() {
    ibex_handler_top--;
}

static inline void* ibex_perform(const char* op, void* arg) {
    for (int i = ibex_handler_top; i >= 0; i--) {
        if (strcmp(ibex_handler_stack[i].op_name, op) == 0) {
            return ibex_handler_stack[i].handler(arg);
        }
    }
    fprintf(stderr, "Unhandled effect: %s\n", op);
    exit(1);
}

#endif
