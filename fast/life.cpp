// life: a whole Mind Lab life in C++ (step 2 of the C++ move). Built into libbobcore with bobcore.cpp.
#include "rng.hpp"

extern "C" {

// kind 0: random(); 1: choice(n, p); 2: integers(0, n). count draws into out; the state is updated in place.
void rng_draw(uint64_t* st, int kind, int n, const double* p, int count, double* out) {
    PCG64 g;
    g.set(st);
    for (int i = 0; i < count; ++i)
        out[i] = kind == 0 ? g.random() : kind == 1 ? (double)g.choice(n, p) : (double)g.integers(n);
    g.get(st);
}

}  // extern "C"
