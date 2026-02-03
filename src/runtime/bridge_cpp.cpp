#include "runtime.h"
#include <iostream>
#include <string>
#include <vector>
#include <cmath>

extern "C" {

void ibex_cpp_print(const char* s) {
    std::cout << "[CPP] " << s << std::endl;
}

void* ibex_cpp_call(const char* name, int argc, void** args) {
    std::string func_name(name);
    if (func_name.find("sqrt") != std::string::npos) {
        if (argc > 0) {
            double val = (double)(uintptr_t)args[0];
            return (void*)(uintptr_t)(int)sqrt(val);
        }
        return (void*)(uintptr_t)0;
    }
    return NULL;
}

}
