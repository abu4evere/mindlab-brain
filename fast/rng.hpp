// numpy's default generator (PCG64, XSL-RR 128/64) and the three draws a Mind Lab life uses, bit for bit:
//   random()          next_double: (next64 >> 11) * 2^-53
//   choice(n, p)      cdf = cumsum(p); cdf /= cdf[-1]; u = random(); first i with cdf[i] > u (searchsorted right)
//   integers(0, n)    numpy's bounded draw for a range below 2^32: Lemire's method on the buffered 32-bit stream
// The state goes in and out as numpy's bit_generator.state (state, inc, has_uint32, uinteger); checked against numpy
// in check_life.py before anything uses it.
#pragma once
#include <cstdint>

typedef unsigned __int128 u128;

struct PCG64 {
    u128 state, inc;
    int has32;
    uint32_t u32;

    static u128 mult() { return ((u128)0x2360ED051FC65DA4ULL << 64) | (u128)0x4385DF649FCCF645ULL; }

    uint64_t next64() {
        state = state * mult() + inc;
        uint64_t hi = (uint64_t)(state >> 64), lo = (uint64_t)state;
        unsigned rot = (unsigned)(state >> 122);
        uint64_t x = hi ^ lo;
        return (x >> rot) | (x << ((64 - rot) & 63));
    }
    uint32_t next32() {
        if (has32) { has32 = 0; return u32; }
        uint64_t n = next64();
        has32 = 1;
        u32 = (uint32_t)(n >> 32);
        return (uint32_t)(n & 0xffffffffULL);
    }
    double random() { return (double)(next64() >> 11) * (1.0 / 9007199254740992.0); }

    int choice(int n, const double* p) {
        double cdf[16];
        double s = 0.0;
        for (int i = 0; i < n; ++i) { s += p[i]; cdf[i] = s; }
        double last = cdf[n - 1];
        for (int i = 0; i < n; ++i) cdf[i] /= last;
        double u = random();
        int i = 0;
        while (i < n && !(cdf[i] > u)) ++i;          // searchsorted side='right': first cdf[i] > u
        return i < n ? i : n - 1;
    }

    // integers(0, n) for 1 <= n < 2^32 (numpy: rng = n - 1; rng == 0 draws nothing)
    int64_t integers(int64_t n) {
        uint32_t rng = (uint32_t)(n - 1);
        if (rng == 0) return 0;
        uint32_t rng_excl = rng + 1;
        uint64_t m = (uint64_t)next32() * rng_excl;
        uint32_t left = (uint32_t)m;
        if (left < rng_excl) {
            uint32_t threshold = (uint32_t)(-rng_excl) % rng_excl;
            while (left < threshold) {
                m = (uint64_t)next32() * rng_excl;
                left = (uint32_t)m;
            }
        }
        return (int64_t)(m >> 32);
    }

    void get(uint64_t* s) const {                    // s: state hi, lo, inc hi, lo, has32, u32
        s[0] = (uint64_t)(state >> 64); s[1] = (uint64_t)state;
        s[2] = (uint64_t)(inc >> 64); s[3] = (uint64_t)inc;
        s[4] = (uint64_t)has32; s[5] = (uint64_t)u32;
    }
    void set(const uint64_t* s) {
        state = ((u128)s[0] << 64) | s[1];
        inc = ((u128)s[2] << 64) | s[3];
        has32 = (int)s[4]; u32 = (uint32_t)s[5];
    }
};
