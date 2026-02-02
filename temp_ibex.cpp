#include "runtime/runtime.h"
#include <iostream>
#include <vector>
#include <string>

extern "C" {
  int main();
}

extern "C" int main() {
    void* root = NULL;
    void* v = NULL;
    void* v1 = NULL;
    void* v10 = NULL;
    void* v2 = NULL;
    void* v3 = NULL;
    void* v4 = NULL;
    void* v5 = NULL;
    void* v6 = NULL;
    void* v7 = NULL;
    void* v8 = NULL;
    void* v9 = NULL;
    v1 = (void*)Vec;
    v2 = ((void*(*)(void*))v1)();
    v = v2;
    v4 = (void*)(uintptr_t)42;
    void* ffi_args_v3[] = {v4};
    v3 = ibex_ffi_call("v", "push_back", 1, ffi_args_v3);
    v5 = ibex_string_create("C++ Interop: Added 42 to vector");
    ibex_print_str((IbexString*)v5);
    v6 = NULL;
    v8 = (void*)(uintptr_t)144;
    void* ffi_args_v7[] = {v8};
    v7 = ibex_ffi_call("cpp_math", "sqrt", 1, ffi_args_v7);
    root = v7;
    v9 = ibex_string_create("C++ Math: sqrt(144) = 12");
    ibex_print_str((IbexString*)v9);
    v10 = NULL;
    return 0;
}
