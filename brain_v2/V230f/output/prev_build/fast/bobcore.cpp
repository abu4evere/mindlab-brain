// bobcore: Bob's planner (MoveVIN / MoveVINA, workbench/W3p/brain_mv.py and brain_v2/V215/v215.py) in C++.
// Step 1 of the C++ move (13-14 Dec 2026). The same arithmetic, in the same order where it matters, as the Python:
//   r(x)   = sum_j lev_j (W_j . patch(x)) + br              (patch = the 5 channels x the 3 x 3 window, zero-padded)
//   p(x)   = sigmoid(Wp . patch(x) + bp)
//   m_a(x) = p(x+a) v(x+a) + (1 - p(x+a)) v(x)   (4 moves; m_stay = v; off the map p = 0)
//   q_a    = gam m_a + r,  v = max_a q_a (first maximum, as numpy's argmax),  K rounds
// Compile without fused multiply-add (-ffp-contract=off) so each product is rounded as numpy rounds it.
// All arrays are C-contiguous float64 (int32 for rows, uint8 for the argmax trace), allocated by the caller.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <functional>
#include <string>
#include <unordered_map>
#include <vector>

static const int N = 15, C = 5, NP = C * 9, K = 30, NN = N * N;
static const int MOVES[4][2] = {{0, -1}, {0, 1}, {1, 0}, {-1, 0}};   // (dx, dy): north, south, east, west

static const int CMAX = 8;                                          // most channels a map may have (V2-26: 6)
static inline void patch(const double* map, int y, int x, double* out, int nc = C) {   // map: (nc, N, N)
    for (int c = 0; c < nc; ++c)
        for (int ky = 0; ky < 3; ++ky)
            for (int kx = 0; kx < 3; ++kx) {
                int yy = y + ky - 1, xx = x + kx - 1;
                out[c * 9 + ky * 3 + kx] = (yy >= 0 && yy < N && xx >= 0 && xx < N) ? map[(c * N + yy) * N + xx] : 0.0;
            }
}

// value at (y+dy, x+dx) of a (N, N) array, 0 off the map
static inline double shifted(const double* a, int y, int x, int dx, int dy) {
    int yy = y + dy, xx = x + dx;
    return (yy >= 0 && yy < N && xx >= 0 && xx < N) ? a[yy * N + xx] : 0.0;
}

// the shared second half of the plan: the neighbours' passability, then K rounds of value iteration
static void vi(int T, const double* r, const double* pas, double gam, double* pn, double* vtr,
               unsigned char* amtr, double* q, double* v) {
    const size_t TS = (size_t)T * NN;
    static thread_local std::vector<double> vp, nxt, qa;
    for (int a = 0; a < 4; ++a)
        for (int t = 0; t < T; ++t)
            for (int y = 0; y < N; ++y)
                for (int xx = 0; xx < N; ++xx)
                    pn[a * TS + t * NN + y * N + xx] = shifted(pas + t * NN, y, xx, MOVES[a][0], MOVES[a][1]);
    // value iteration on padded maps (zero border); q for the 5 moves side by side, then the first maximum
    const int W2 = N + 2, PS = W2 * W2;
    int off[4];
    for (int a = 0; a < 4; ++a) off[a] = MOVES[a][1] * W2 + MOVES[a][0];
    vp.assign((size_t)T * PS, 0.0);
    nxt.resize(TS);
    qa.resize(5 * NN);
    for (int t = 0; t < T; ++t)
        for (int y = 0; y < N; ++y)
            std::memcpy(&vp[(size_t)t * PS + (y + 1) * W2 + 1], r + t * NN + y * N, N * sizeof(double));
    for (int k = 0; k < K; ++k) {
        double* vk = vtr + k * TS;
        unsigned char* ak = amtr + k * TS;
        for (int t = 0; t < T; ++t) {
            const double* vt = &vp[(size_t)t * PS];
            const size_t base = (size_t)t * NN;
            for (int y = 0; y < N; ++y) {
                const double* row = vt + (y + 1) * W2 + 1;
                const size_t rb = base + y * N;
                for (int xx = 0; xx < N; ++xx) vk[rb + xx] = row[xx];
                for (int a = 0; a < 4; ++a) {
                    const double* pa = pn + a * TS + rb;
                    const double* nb = row + off[a];
                    double* qo = &qa[a * NN + y * N];
                    for (int xx = 0; xx < N; ++xx) {
                        double p = pa[xx], here = row[xx];
                        double a1 = p * nb[xx];
                        double a2 = (1.0 - p) * here;
                        qo[xx] = gam * (a1 + a2) + r[rb + xx];
                    }
                }
                double* q4 = &qa[4 * NN + y * N];
                for (int xx = 0; xx < N; ++xx) q4[xx] = gam * row[xx] + r[rb + xx];
                for (int xx = 0; xx < N; ++xx) {
                    double best = qa[0 * NN + y * N + xx];
                    int am = 0;
                    for (int a = 1; a < 5; ++a) {
                        double qv = qa[a * NN + y * N + xx];
                        if (qv > best) { best = qv; am = a; }
                    }
                    ak[rb + xx] = (unsigned char)am;
                    nxt[rb + xx] = best;
                }
                if (k == K - 1)
                    for (int a = 0; a < 5; ++a) std::memcpy(q + a * TS + rb, &qa[a * NN + y * N], N * sizeof(double));
            }
        }
        for (int t = 0; t < T; ++t)
            for (int y = 0; y < N; ++y)
                std::memcpy(&vp[(size_t)t * PS + (y + 1) * W2 + 1], &nxt[(size_t)t * NN + y * N], N * sizeof(double));
    }
    std::memcpy(v, nxt.data(), TS * sizeof(double));
}

extern "C" {

int bob_dims(int* out) { out[0] = N; out[1] = C; out[2] = K; return 1; }

// nlev = number of level weights (W0 plus one per level); levels: (T, nlev-1); W: (nlev, 45); Wp: (45)
// out: r, pas (T,N,N); pn (4,T,N,N); vtr (K,T,N,N); amtr (K,T,N,N); q (5,T,N,N); v (T,N,N)
// (v3, 14 Dec: cells side by side so the processor can do several at once; each cell's sums still run in the same
// order, i = 0..44, so every value is as before)
// V2-26: the same plan for maps of nc channels (W: (nlev, 9 nc), Wp: (9 nc)); nc = 5 is Bob's own, unchanged
void bob_plan_c(int nc, int T, int nlev, const double* maps, const double* levels, const double* W, double br,
                const double* Wp, double bp, double gam,
                double* r, double* pas, double* pn, double* vtr, unsigned char* amtr, double* q, double* v) {
    const size_t TS = (size_t)T * NN;
    const int NPc = nc * 9;
    static thread_local std::vector<double> X, part, tot, u, lev;
    X.resize(NPc * TS); part.resize(TS); tot.resize(TS); u.resize(TS); lev.resize(TS);
    // the patches, input-major: X[i][c]
    for (int t = 0; t < T; ++t) {
        const double* mp = maps + (size_t)t * nc * NN;
        for (int ch = 0; ch < nc; ++ch)
            for (int ky = 0; ky < 3; ++ky)
                for (int kx = 0; kx < 3; ++kx) {
                    double* Xi = &X[(size_t)(ch * 9 + ky * 3 + kx) * TS + (size_t)t * NN];
                    for (int y = 0; y < N; ++y)
                        for (int xx = 0; xx < N; ++xx) {
                            int yy = y + ky - 1, x2 = xx + kx - 1;
                            Xi[y * N + xx] = (yy >= 0 && yy < N && x2 >= 0 && x2 < N) ? mp[(ch * N + yy) * N + x2] : 0.0;
                        }
                }
    }
    std::fill(tot.begin(), tot.end(), 0.0);
    for (int j = 0; j < nlev; ++j) {
        std::fill(part.begin(), part.end(), 0.0);
        for (int i = 0; i < NPc; ++i) {
            const double w = W[j * NPc + i];
            const double* Xi = &X[(size_t)i * TS];
            for (size_t c = 0; c < TS; ++c) part[c] += Xi[c] * w;
        }
        for (int t = 0; t < T; ++t) {
            double l = j == 0 ? 1.0 : levels[t * (nlev - 1) + j - 1];
            for (int c = 0; c < NN; ++c) tot[(size_t)t * NN + c] += part[(size_t)t * NN + c] * l;
        }
    }
    for (size_t c = 0; c < TS; ++c) r[c] = tot[c] + br;
    std::fill(u.begin(), u.end(), 0.0);
    for (int i = 0; i < NPc; ++i) {
        const double w = Wp[i];
        const double* Xi = &X[(size_t)i * TS];
        for (size_t c = 0; c < TS; ++c) u[c] += Xi[c] * w;
    }
    for (size_t c = 0; c < TS; ++c) pas[c] = 1.0 / (1.0 + std::exp(-(u[c] + bp)));
    vi(T, r, pas, gam, pn, vtr, amtr, q, v);
}

void bob_plan(int T, int nlev, const double* maps, const double* levels, const double* W, double br,
              const double* Wp, double bp, double gam,
              double* r, double* pas, double* pn, double* vtr, unsigned char* amtr, double* q, double* v) {
    bob_plan_c(C, T, nlev, maps, levels, W, br, Wp, bp, gam, r, pas, pn, vtr, amtr, q, v);
}

}  // extern "C"

// the shared first part of the backward pass: the head, the critic and the K rounds, down to dr and dpas per cell;
// scal[2..5] = g, lb, wv, bv and gbo are written here
static void core_back(int T, double beta, double wv, double gam, const double* pas, const double* pn,
                      const double* vtr, const unsigned char* amtr, const double* q, const double* v,
                      int R, const int* rows, const double* dl, const double* dv,
                      std::vector<double>& dr, std::vector<double>& dpas, double* scal, double* gbo) {
    (void)pas;
    const size_t TS = (size_t)T * NN;
    double glb = 0.0, gwv = 0.0, gbv = 0.0;
    for (int a = 0; a < 5; ++a) gbo[a] = 0.0;
    dr.assign(TS, 0.0);
    dpas.assign(TS, 0.0);
    std::vector<double> dq(5 * TS, 0.0), dvn(TS, 0.0), dvp(TS), dm(5 * TS);
    for (int i = 0; i < R; ++i) {
        int c = rows[i];
        for (int a = 0; a < 5; ++a) {
            gbo[a] += dl[i * 5 + a];
            glb += dl[i * 5 + a] * q[a * TS + c];
            dq[a * TS + c] += beta * dl[i * 5 + a];
        }
        gwv += dv[i] * v[c];
        gbv += dv[i];
        dvn[c] += wv * dv[i];
    }
    glb *= beta;
    double dgam = 0.0;
    for (int k = K - 1; k >= 0; --k) {
        const double* vp = vtr + k * TS;
        const unsigned char* am = amtr + k * TS;
        const bool full = k == K - 1;
        // this round's dq (full in the last round; elsewhere dvn at the chosen move), its sums, and dm = gam dq
        for (int t = 0; t < T; ++t)
            for (int y = 0; y < N; ++y)
                for (int xx = 0; xx < N; ++xx) {
                    size_t c = (size_t)t * NN + y * N + xx;
                    double d[5];
                    if (full) {
                        for (int a = 0; a < 5; ++a) d[a] = dq[a * TS + c];
                        d[am[c]] += dvn[c];
                    } else {
                        for (int a = 0; a < 5; ++a) d[a] = 0.0;
                        d[am[c]] = dvn[c];
                    }
                    dr[c] += (((d[0] + d[1]) + d[2]) + d[3]) + d[4];
                    double here = vp[c];
                    for (int a = 0; a < 5; ++a) {
                        dm[a * TS + c] = gam * d[a];
                        if (d[a] == 0.0) continue;
                        double m;
                        if (a < 4) {
                            double p = pn[a * TS + c];
                            double a1 = p * shifted(vp + t * NN, y, xx, MOVES[a][0], MOVES[a][1]);
                            double a2 = (1.0 - p) * here;
                            m = a1 + a2;
                        } else m = here;
                        dgam += d[a] * m;
                    }
                }
        // pull: each cell gathers its own part and the part its neighbour sends it, move by move
        for (int t = 0; t < T; ++t)
            for (int y = 0; y < N; ++y)
                for (int xx = 0; xx < N; ++xx) {
                    size_t c = (size_t)t * NN + y * N + xx;
                    double val = dm[4 * TS + c], here = vp[c];
                    for (int a = 0; a < 4; ++a) {
                        val += dm[a * TS + c] * (1.0 - pn[a * TS + c]);
                        int sy = y - MOVES[a][1], sx = xx - MOVES[a][0];
                        if (sy >= 0 && sy < N && sx >= 0 && sx < N) {
                            size_t s = (size_t)t * NN + sy * N + sx;
                            double dms = dm[a * TS + s];
                            if (dms != 0.0) {
                                val += dms * pn[a * TS + s];
                                dpas[c] += dms * (here - vp[s]);
                            }
                        }
                    }
                    dvp[c] = val;
                }
        dvn.swap(dvp);
    }
    for (size_t c = 0; c < TS; ++c) dr[c] += dvn[c];
    scal[2] = dgam * gam * (1.0 - gam); scal[3] = glb; scal[4] = gwv; scal[5] = gbv;
}

extern "C" {

// rows: (R) cell indices t*N*N + y*N + x; dl: (R, 5); dv: (R). Gradients are written (not added):
// gW (nlev, 45), gWp (45), scal = [br, bp, g, lb, wv, bv], gbo (5)
// (v2, 14 Dec: before the last round only the chosen move carries a gradient, so only it is visited; each cell's
// sums are taken in Python's order: dvp = dm_stay, then for each move its own part and its neighbour's part)
void bob_backprop_c(int nc, int T, int nlev, const double* maps, const double* levels, double beta, double wv,
                    double gam, const double* r, const double* pas, const double* pn, const double* vtr,
                    const unsigned char* amtr, const double* q, const double* v,
                    int R, const int* rows, const double* dl, const double* dv,
                    double* gW, double* gWp, double* scal, double* gbo) {
    (void)r;
    const int NPc = nc * 9;
    const size_t TS = (size_t)T * NN;
    std::vector<double> dr, dpas;
    core_back(T, beta, wv, gam, pas, pn, vtr, amtr, q, v, R, rows, dl, dv, dr, dpas, scal, gbo);
    for (int i = 0; i < nlev * NPc; ++i) gW[i] = 0.0;
    for (int i = 0; i < NPc; ++i) gWp[i] = 0.0;
    double gbp = 0.0, gbr = 0.0, x[CMAX * 9];
    for (int t = 0; t < T; ++t) {
        const double* mp = maps + (size_t)t * nc * NN;
        for (int y = 0; y < N; ++y)
            for (int xx = 0; xx < N; ++xx) {
                size_t c = (size_t)t * NN + y * N + xx;
                double du = dpas[c] * pas[c] * (1.0 - pas[c]);
                double drc = dr[c];
                gbp += du;
                gbr += drc;
                if (du == 0.0 && drc == 0.0) continue;
                patch(mp, y, xx, x, nc);
                for (int i = 0; i < NPc; ++i) gWp[i] += x[i] * du;
                for (int j = 0; j < nlev; ++j) {
                    double lev = j == 0 ? 1.0 : levels[t * (nlev - 1) + j - 1];
                    double d = drc * lev;
                    for (int i = 0; i < NPc; ++i) gW[j * NPc + i] += x[i] * d;
                }
            }
    }
    scal[0] = gbr; scal[1] = gbp;
}

void bob_backprop(int T, int nlev, const double* maps, const double* levels, double beta, double wv, double gam,
                  const double* r, const double* pas, const double* pn, const double* vtr,
                  const unsigned char* amtr, const double* q, const double* v,
                  int R, const int* rows, const double* dl, const double* dv,
                  double* gW, double* gWp, double* scal, double* gbo) {
    bob_backprop_c(C, T, nlev, maps, levels, beta, wv, gam, r, pas, pn, vtr, amtr, q, v, R, rows, dl, dv, gW, gWp,
                   scal, gbo);
}

}  // extern "C"

// ------------------------------------------------------------------------------------------------ V2-25: coded filters
// Each cell's 3 x 3 patch (45 numbers) plus a constant 1 (46 inputs) becomes a list of nf (index, value) features:
//   mode 0 DENSE: the 46 inputs themselves (index i, value x_i)
//   mode 1 FLY: M units, unit u = sum_s pw[u,s] x[pidx[u,s]] over its 6 inputs (positive weights summing to 1); the k
//          largest stay active with value 1 (ties: the lower unit first); listed by unit index
//   mode 2 RANDOM-TOPK: k units picked by a hash of the 46 inputs' exact bits and hseed (the same patch, the same
//          units; a slightly different patch, unrelated units); value 1; listed by unit index
// The plan then reads r(x) = sum_j lev_j sum_e val_e W_j[idx_e], p(x) = sigmoid(sum_e val_e Wp[idx_e]) (no biases).
static const int NX = NP + 1, FAN = 6;

static inline uint64_t mix64(uint64_t z) {
    z += 0x9E3779B97F4A7C15ULL;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

// the projection's inverted lists (for each input, its units and weights in unit order), built once per projection
struct Inv {
    uint64_t key = 0;
    std::vector<int> start, unit;
    std::vector<double> w;
};
static const Inv& inv_of(int M, const int* pidx, const double* pw) {
    static thread_local Inv iv;
    uint64_t key = mix64((uint64_t)M);
    for (int e = 0; e < M * FAN; ++e) {
        uint64_t b;
        std::memcpy(&b, &pw[e], 8);
        key = mix64(key ^ (uint64_t)(uint32_t)pidx[e] ^ (b << 1));
    }
    if (iv.key == key && (int)iv.unit.size() == M * FAN) return iv;
    iv.key = key;
    iv.start.assign(NX + 1, 0);
    for (int u = 0; u < M; ++u)
        for (int j = 0; j < FAN; ++j) iv.start[pidx[u * FAN + j] + 1]++;
    for (int i = 0; i < NX; ++i) iv.start[i + 1] += iv.start[i];
    iv.unit.assign(M * FAN, 0);
    iv.w.assign(M * FAN, 0.0);
    std::vector<int> fill(iv.start.begin(), iv.start.end() - 1);
    for (int u = 0; u < M; ++u)
        for (int j = 0; j < FAN; ++j) {
            int i = pidx[u * FAN + j], e = fill[i]++;
            iv.unit[e] = u;
            iv.w[e] = pw[u * FAN + j];
        }
    return iv;
}

static void code_one(const double* x, int mode, int M, int k, const Inv* ivp, uint64_t hseed,
                     int* idx, double* val, std::vector<double>& act, std::vector<int>& order) {
    if (mode == 0) {
        for (int i = 0; i < NX; ++i) { idx[i] = i; val[i] = x[i]; }
        return;
    }
    if (mode == 1) {
        // unit u = sum over its inputs in input order (pidx is sorted within each unit); computed input by input
        // through the inverted lists, skipping inputs at 0 (adding a zero term changes no sum)
        act.assign(M, 0.0);
        const Inv& iv = *ivp;
        for (int i = 0; i < NX; ++i) {
            const double xi = x[i];
            if (xi == 0.0) continue;
            for (int e = iv.start[i]; e < iv.start[i + 1]; ++e) act[iv.unit[e]] += iv.w[e] * xi;
        }
        // the k-th largest value, then one pass in unit order: every unit above it, and at it the lowest units
        // (a min-heap of the k largest so far; its top is the k-th largest value)
        static thread_local std::vector<double> hp;
        hp.assign(act.begin(), act.begin() + k);
        std::make_heap(hp.begin(), hp.end(), std::greater<double>());
        for (int u = k; u < M; ++u)
            if (act[u] > hp.front()) {
                std::pop_heap(hp.begin(), hp.end(), std::greater<double>());
                hp.back() = act[u];
                std::push_heap(hp.begin(), hp.end(), std::greater<double>());
            }
        const double th = hp.front();
        int above = 0;
        for (int u = 0; u < M; ++u) above += act[u] > th;
        int ties = k - above, e = 0;
        for (int u = 0; u < M && e < k; ++u)
            if (act[u] > th || (act[u] == th && ties-- > 0)) { idx[e] = u; val[e] = 1.0; ++e; }
        return;
    }
    uint64_t h = mix64(hseed);
    for (int i = 0; i < NX; ++i) {
        double xi = x[i] + 0.0;                       // -0.0 and 0.0 hash alike
        uint64_t b;
        std::memcpy(&b, &xi, 8);
        h = mix64(h ^ b);
    }
    order.clear();
    while ((int)order.size() < k) {
        h = mix64(h);
        int u = (int)(h % (uint64_t)M);
        if (std::find(order.begin(), order.end(), u) == order.end()) order.push_back(u);
    }
    std::sort(order.begin(), order.end());
    for (int e = 0; e < k; ++e) { idx[e] = order[e]; val[e] = 1.0; }
}

extern "C" {

// features of n given inputs (n, 46): idx (n, nf) int32, val (n, nf)
void bob_code_rows(int n, const double* xs, int mode, int M, int k, const int* pidx, const double* pw, uint64_t hseed,
                   int* idx, double* val) {
    const int nf = mode == 0 ? NX : k;
    const Inv* iv = mode == 1 ? &inv_of(M, pidx, pw) : nullptr;
    std::vector<double> act;
    std::vector<int> order;
    for (int i = 0; i < n; ++i)
        code_one(xs + (size_t)i * NX, mode, M, k, iv, hseed, idx + (size_t)i * nf, val + (size_t)i * nf, act, order);
}

// features of every cell of T maps (T, C, N, N): idx (T*N*N, nf), val (T*N*N, nf)
void bob_code_maps(int T, const double* maps, int mode, int M, int k, const int* pidx, const double* pw,
                   uint64_t hseed, int* idx, double* val) {
    const int nf = mode == 0 ? NX : k;
    const Inv* iv = mode == 1 ? &inv_of(M, pidx, pw) : nullptr;
    std::vector<double> act;
    std::vector<int> order;
    double x[NX];
    x[NP] = 1.0;
    std::unordered_map<std::string, size_t> done;              // a patch met before in this call: copy its code
    for (int t = 0; t < T; ++t)
        for (int y = 0; y < N; ++y)
            for (int xx = 0; xx < N; ++xx) {
                size_t c = (size_t)t * NN + y * N + xx;
                patch(maps + (size_t)t * C * NN, y, xx, x);
                for (int i = 0; i < NP; ++i) x[i] += 0.0;
                std::string key((const char*)x, sizeof(x));
                auto it = done.find(key);
                if (it != done.end() && mode != 0) {
                    std::memcpy(idx + c * nf, idx + it->second * nf, nf * sizeof(int));
                    std::memcpy(val + c * nf, val + it->second * nf, nf * sizeof(double));
                    continue;
                }
                code_one(x, mode, M, k, iv, hseed, idx + c * nf, val + c * nf, act, order);
                if (mode != 0) done.emplace(std::move(key), c);
            }
}

// the plan from features: W (nlev, M), Wp (M); outputs as bob_plan
void bob_plan_feat(int T, int nlev, int nf, const int* idx, const double* val, const double* levels, int M,
                   const double* W, const double* Wp, double gam,
                   double* r, double* pas, double* pn, double* vtr, unsigned char* amtr, double* q, double* v) {
    const size_t TS = (size_t)T * NN;
    for (int t = 0; t < T; ++t)
        for (int c = 0; c < NN; ++c) {
            size_t cc = (size_t)t * NN + c;
            const int* ix = idx + cc * nf;
            const double* vx = val + cc * nf;
            double tot = 0.0;
            for (int j = 0; j < nlev; ++j) {
                const double* Wj = W + (size_t)j * M;
                double part = 0.0;
                for (int e = 0; e < nf; ++e) part += vx[e] * Wj[ix[e]];
                tot += part * (j == 0 ? 1.0 : levels[t * (nlev - 1) + j - 1]);
            }
            r[cc] = tot;
            double u = 0.0;
            for (int e = 0; e < nf; ++e) u += vx[e] * Wp[ix[e]];
            pas[cc] = 1.0 / (1.0 + std::exp(-u));
        }
    (void)TS;
    vi(T, r, pas, gam, pn, vtr, amtr, q, v);
}

// its backward pass: gW (nlev, M), gWp (M), scal = [0, 0, g, lb, wv, bv], gbo (5); written, not added
void bob_backprop_feat(int T, int nlev, int nf, const int* idx, const double* val, const double* levels, int M,
                       double beta, double wv, double gam, const double* pas, const double* pn, const double* vtr,
                       const unsigned char* amtr, const double* q, const double* v,
                       int R, const int* rows, const double* dl, const double* dv,
                       double* gW, double* gWp, double* scal, double* gbo) {
    const size_t TS = (size_t)T * NN;
    std::vector<double> dr, dpas;
    core_back(T, beta, wv, gam, pas, pn, vtr, amtr, q, v, R, rows, dl, dv, dr, dpas, scal, gbo);
    std::fill(gW, gW + (size_t)nlev * M, 0.0);
    std::fill(gWp, gWp + M, 0.0);
    for (size_t c = 0; c < TS; ++c) {
        double du = dpas[c] * pas[c] * (1.0 - pas[c]), drc = dr[c];
        if (du == 0.0 && drc == 0.0) continue;
        const int* ix = idx + c * nf;
        const double* vx = val + c * nf;
        const int t = (int)(c / NN);
        for (int e = 0; e < nf; ++e) gWp[ix[e]] += vx[e] * du;
        for (int j = 0; j < nlev; ++j) {
            double d = drc * (j == 0 ? 1.0 : levels[t * (nlev - 1) + j - 1]);
            double* gWj = gW + (size_t)j * M;
            for (int e = 0; e < nf; ++e) gWj[ix[e]] += vx[e] * d;
        }
    }
    scal[0] = 0.0; scal[1] = 0.0;
}

}  // extern "C"
