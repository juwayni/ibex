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

#endif
