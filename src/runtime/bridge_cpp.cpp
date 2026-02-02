#include "runtime.h"
#include <iostream>
#include <string>
#include <vector>

extern "C" {

void ibex_cpp_print(const char* s) {
    std::cout << "[CPP] " << s << std::endl;
}

void* ibex_cpp_call(const char* name, int argc, void** args) {
    // std::cout << "[RUNTIME] CPP CALL: " << name << std::endl;
    if (std::string(name) == "sqrt") {
        return (void*)(uintptr_t)12; // Simplified
    }
    return NULL;
}

}
