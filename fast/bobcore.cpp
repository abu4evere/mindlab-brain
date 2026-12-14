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
void bob_plan(int T, int nlev, const double* maps, const double* levels, const double* W, double br,
              const double* Wp, double bp, double gam,
              double* r, double* pas, double* pn, double* vtr, unsigned char* amtr, double* q, double* v) {
    double x[NP];
    for (int t = 0; t < T; ++t) {
        const double* mp = maps + (size_t)t * C * NN;
        for (int y = 0; y < N; ++y)
            for (int xx = 0; xx < N; ++xx) {
                patch(mp, y, xx, x);
                double tot = 0.0;
                for (int j = 0; j < nlev; ++j) {
                    double part = 0.0;
                    for (int i = 0; i < NP; ++i) part += x[i] * W[j * NP + i];
                    double lev = j == 0 ? 1.0 : levels[t * (nlev - 1) + j - 1];
                    tot += part * lev;
                }
                r[t * NN + y * N + xx] = tot + br;
                double u = 0.0;
                for (int i = 0; i < NP; ++i) u += x[i] * Wp[i];
                pas[t * NN + y * N + xx] = 1.0 / (1.0 + std::exp(-(u + bp)));
            }
    }
    const size_t TS = (size_t)T * NN;
    for (int a = 0; a < 4; ++a)
        for (int t = 0; t < T; ++t)
            for (int y = 0; y < N; ++y)
                for (int xx = 0; xx < N; ++xx)
                    pn[a * TS + t * NN + y * N + xx] = shifted(pas + t * NN, y, xx, MOVES[a][0], MOVES[a][1]);
    std::vector<double> cur(r, r + TS), nxt(TS);
    for (int k = 0; k < K; ++k) {
        std::memcpy(vtr + k * TS, cur.data(), TS * sizeof(double));
        for (int t = 0; t < T; ++t) {
            const double* vt = cur.data() + t * NN;
            for (int y = 0; y < N; ++y)
                for (int xx = 0; xx < N; ++xx) {
                    size_t c = (size_t)t * NN + y * N + xx;
                    double here = vt[y * N + xx], best = 0.0;
                    int am = 0;
                    for (int a = 0; a < 5; ++a) {
                        double m;
                        if (a < 4) {
                            double p = pn[a * TS + c], qn = 1.0 - p;
                            double a1 = p * shifted(vt, y, xx, MOVES[a][0], MOVES[a][1]);
                            double a2 = qn * here;
                            m = a1 + a2;
                        } else m = here;
                        double g = gam * m;
                        double qa = g + r[c];
                        if (k == K - 1) q[a * TS + c] = qa;
                        if (a == 0 || qa > best) { best = qa; am = a; }
                    }
                    amtr[k * TS + c] = (unsigned char)am;
                    nxt[c] = best;
                }
        }
        cur.swap(nxt);
    }
    std::memcpy(v, cur.data(), TS * sizeof(double));
}

// rows: (R) cell indices t*N*N + y*N + x; dl: (R, 5); dv: (R). Gradients are written (not added):
// gW (nlev, 45), gWp (45), scal = [br, bp, g, lb, wv, bv], gbo (5)
void bob_backprop(int T, int nlev, const double* maps, const double* levels, double beta, double wv, double gam,
                  const double* r, const double* pas, const double* pn, const double* vtr,
                  const unsigned char* amtr, const double* q, const double* v,
                  int R, const int* rows, const double* dl, const double* dv,
                  double* gW, double* gWp, double* scal, double* gbo) {
    const size_t TS = (size_t)T * NN;
    double glb = 0.0, gwv = 0.0, gbv = 0.0;
    for (int a = 0; a < 5; ++a) gbo[a] = 0.0;
    std::vector<double> dq(5 * TS, 0.0), dvn(TS, 0.0), dr(TS, 0.0), dpas(TS, 0.0), dvp(TS);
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
        if (k < K - 1) std::fill(dq.begin(), dq.end(), 0.0);
        for (size_t c = 0; c < TS; ++c) dq[am[c] * TS + c] += dvn[c];
        for (size_t c = 0; c < TS; ++c) {
            double s = 0.0;
            for (int a = 0; a < 5; ++a) s += dq[a * TS + c];
            dr[c] += s;
        }
        for (int t = 0; t < T; ++t)
            for (int y = 0; y < N; ++y)
                for (int xx = 0; xx < N; ++xx) {
                    size_t c = (size_t)t * NN + y * N + xx;
                    double here = vp[c];
                    for (int a = 0; a < 5; ++a) {
                        double m;
                        if (a < 4) {
                            double p = pn[a * TS + c], qn = 1.0 - p;
                            double a1 = p * shifted(vp + t * NN, y, xx, MOVES[a][0], MOVES[a][1]);
                            double a2 = qn * here;
                            m = a1 + a2;
                        } else m = here;
                        dgam += dq[a * TS + c] * m;
                    }
                }
        for (size_t c = 0; c < TS; ++c) dvp[c] = gam * dq[4 * TS + c];
        for (int a = 0; a < 4; ++a) {
            int dx = MOVES[a][0], dy = MOVES[a][1];
            for (int t = 0; t < T; ++t)
                for (int y = 0; y < N; ++y)
                    for (int xx = 0; xx < N; ++xx) {
                        size_t c = (size_t)t * NN + y * N + xx;
                        double dm = gam * dq[a * TS + c], p = pn[a * TS + c];
                        dvp[c] += dm * (1.0 - p);
                        int yy = y + dy, x2 = xx + dx;
                        if (yy >= 0 && yy < N && x2 >= 0 && x2 < N) {
                            size_t c2 = (size_t)t * NN + yy * N + x2;
                            dvp[c2] += dm * p;
                            dpas[c2] += dm * (vp[c2] - vp[c]);
                        }
                    }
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
                patch(mp, y, xx, x);
                double du = dpas[c] * pas[c] * (1.0 - pas[c]);
                gbp += du;
                gbr += dr[c];
                for (int i = 0; i < NP; ++i) gWp[i] += x[i] * du;
                for (int j = 0; j < nlev; ++j) {
                    double lev = j == 0 ? 1.0 : levels[t * (nlev - 1) + j - 1];
                    double d = dr[c] * lev;
                    for (int i = 0; i < NP; ++i) gW[j * NP + i] += x[i] * d;
                }
            }
    }
    scal[0] = gbr; scal[1] = gbp; scal[2] = gg; scal[3] = glb; scal[4] = gwv; scal[5] = gbv;
}

}  // extern "C"
