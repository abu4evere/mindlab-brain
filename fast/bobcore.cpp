// bobcore: Bob's planner (MoveVIN / MoveVINA, workbench/W3p/brain_mv.py and brain_v2/V215/v215.py) in C++.
// Step 1 of the C++ move (13-14 Dec 2026). The same arithmetic, in the same order where it matters, as the Python:
//   r(x)   = sum_j lev_j (W_j . patch(x)) + br              (patch = the 5 channels x the 3 x 3 window, zero-padded)
//   p(x)   = sigmoid(Wp . patch(x) + bp)
//   m_a(x) = p(x+a) v(x+a) + (1 - p(x+a)) v(x)   (4 moves; m_stay = v; off the map p = 0)
//   q_a    = gam m_a + r,  v = max_a q_a (first maximum, as numpy's argmax),  K rounds
// Compile without fused multiply-add (-ffp-contract=off) so each product is rounded as numpy rounds it.
// All arrays are C-contiguous float64 (int32 for rows, uint8 for the argmax trace), allocated by the caller.
#include <cmath>
#include <cstring>
#include <vector>

static const int N = 15, C = 5, NP = C * 9, K = 30, NN = N * N;
static const int MOVES[4][2] = {{0, -1}, {0, 1}, {1, 0}, {-1, 0}};   // (dx, dy): north, south, east, west

static inline void patch(const double* map, int y, int x, double* out) {   // map: (C, N, N)
    for (int c = 0; c < C; ++c)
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

extern "C" {

int bob_dims(int* out) { out[0] = N; out[1] = C; out[2] = K; return 1; }

// nlev = number of level weights (W0 plus one per level); levels: (T, nlev-1); W: (nlev, 45); Wp: (45)
// out: r, pas (T,N,N); pn (4,T,N,N); vtr (K,T,N,N); amtr (K,T,N,N); q (5,T,N,N); v (T,N,N)
// (v3, 14 Dec: cells side by side so the processor can do several at once; each cell's sums still run in the same
// order, i = 0..44, so every value is as before)
void bob_plan(int T, int nlev, const double* maps, const double* levels, const double* W, double br,
              const double* Wp, double bp, double gam,
              double* r, double* pas, double* pn, double* vtr, unsigned char* amtr, double* q, double* v) {
    const size_t TS = (size_t)T * NN;
    static thread_local std::vector<double> X, part, tot, u, lev, vp, nxt, qa;
    X.resize(NP * TS); part.resize(TS); tot.resize(TS); u.resize(TS); lev.resize(TS);
    // the patches, input-major: X[i][c]
    for (int t = 0; t < T; ++t) {
        const double* mp = maps + (size_t)t * C * NN;
        for (int ch = 0; ch < C; ++ch)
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
        for (int i = 0; i < NP; ++i) {
            const double w = W[j * NP + i];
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
    for (int i = 0; i < NP; ++i) {
        const double w = Wp[i];
        const double* Xi = &X[(size_t)i * TS];
        for (size_t c = 0; c < TS; ++c) u[c] += Xi[c] * w;
    }
    for (size_t c = 0; c < TS; ++c) pas[c] = 1.0 / (1.0 + std::exp(-(u[c] + bp)));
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

// rows: (R) cell indices t*N*N + y*N + x; dl: (R, 5); dv: (R). Gradients are written (not added):
// gW (nlev, 45), gWp (45), scal = [br, bp, g, lb, wv, bv], gbo (5)
// (v2, 14 Dec: before the last round only the chosen move carries a gradient, so only it is visited; each cell's
// sums are taken in Python's order: dvp = dm_stay, then for each move its own part and its neighbour's part)
void bob_backprop(int T, int nlev, const double* maps, const double* levels, double beta, double wv, double gam,
                  const double* r, const double* pas, const double* pn, const double* vtr,
                  const unsigned char* amtr, const double* q, const double* v,
                  int R, const int* rows, const double* dl, const double* dv,
                  double* gW, double* gWp, double* scal, double* gbo) {
    (void)r;
    const size_t TS = (size_t)T * NN;
    double glb = 0.0, gwv = 0.0, gbv = 0.0;
    for (int a = 0; a < 5; ++a) gbo[a] = 0.0;
    std::vector<double> dq(5 * TS, 0.0), dvn(TS, 0.0), dr(TS, 0.0), dpas(TS, 0.0), dvp(TS), dm(5 * TS);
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
    double gg = dgam * gam * (1.0 - gam);
    for (int i = 0; i < nlev * NP; ++i) gW[i] = 0.0;
    for (int i = 0; i < NP; ++i) gWp[i] = 0.0;
    double gbp = 0.0, gbr = 0.0, x[NP];
    for (int t = 0; t < T; ++t) {
        const double* mp = maps + (size_t)t * C * NN;
        for (int y = 0; y < N; ++y)
            for (int xx = 0; xx < N; ++xx) {
                size_t c = (size_t)t * NN + y * N + xx;
                double du = dpas[c] * pas[c] * (1.0 - pas[c]);
                double drc = dr[c];
                gbp += du;
                gbr += drc;
                if (du == 0.0 && drc == 0.0) continue;
                patch(mp, y, xx, x);
                for (int i = 0; i < NP; ++i) gWp[i] += x[i] * du;
                for (int j = 0; j < nlev; ++j) {
                    double lev = j == 0 ? 1.0 : levels[t * (nlev - 1) + j - 1];
                    double d = drc * lev;
                    for (int i = 0; i < NP; ++i) gW[j * NP + i] += x[i] * d;
                }
            }
    }
    scal[0] = gbr; scal[1] = gbp; scal[2] = gg; scal[3] = glb; scal[4] = gwv; scal[5] = gbv;
}

}  // extern "C"
