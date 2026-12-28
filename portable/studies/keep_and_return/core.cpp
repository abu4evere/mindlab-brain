// STUDY COPY (papers/forgetting_research_plan_v3_2026-12-28.md, step 2): portable/fast/core.cpp plus
//   even = 4, 5 and 6: a memory that keeps the whole life. 4 (rule E) picks the older half evenly. 5 (rule S) picks it by surprise: chance ~ p^alpha, where p is the
//   predictor's error on that moment the last time he learned from it (when he lived it, or relived it) + eps; such a moment teaches with weight (N P)^-beta over the
//   largest weight among this step's picks by surprise. An adaptation of prioritized replay (Schaul et al. 2016) to a model that learns from every moment as it is lived.
//   6 (control X): as 5, but each moment picked by surprise is exchanged for one picked evenly; its weight stays. So the weights are S's and the moments are E's.
//   All keep the same notes; only 5 and 6 read them. The recent half and the scorer's moments are picked evenly under all.
//   pb_dial: the scorer's moments follow the same share of old and new as the predictor's (without it: evenly from the whole life, as in today's Bob). pb_life: these settings. pb_from: he has only the moments from `first` on. pb_gap: under the dial, he does not have the moments from `gap0` to `gap1`. pb_copy: a whole copy of a brain (the arrays of weights are copied in Python).
//   pb_notes, pb_store, pb_picked: only read. With even < 4 and no pb_life it is the engine of portable/fast, bit for bit (check_build.py).
//
// The portable brain's arithmetic in C++ (portable/fast/engine.py is the Python side). The same brain, only faster: every function
// follows its Python twin line by line (named beside it). What stays in Python: learning progress and situations, the worlds, the
// starting weights, every random draw. The weights are the Python agent's own numpy arrays, changed in place.
// Rows of a weight matrix are inputs: y = x @ W. Sums run in order, so results differ from numpy's only by rounding (about 1e-16).
// Since 26 Dec 2026 (design/portable_brain/findings_who_lives_best.md): pb_ways says how the older moments are picked (`even` = place in
// replay.WAYS) and whether inner states are refreshed; pb_own gives a body its own predictor and scorer. Without these calls it is Bob before
// that day. pb_store and pb_picked only read; checks use them.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif
#define R __restrict
typedef std::vector<double> Vec;
#if defined(__x86_64__)
#include <xmmintrin.h>
struct Flush { unsigned old = _mm_getcsr(); Flush() { _mm_setcsr(old | 0x8040); } ~Flush() { _mm_setcsr(old); } };
#elif defined(__aarch64__)
struct Flush { uint64_t old; Flush() { asm volatile("mrs %0, fpcr" : "=r"(old)); uint64_t v = old | (1ull << 24); asm volatile("msr fpcr, %0" : : "r"(v)); } ~Flush() { asm volatile("msr fpcr, %0" : : "r"(old)); } };
#else
struct Flush {};
#endif
// `Flush fz;` at the start of a call: numbers below 1e-307 count as 0 until it returns. An optimiser's running mean shrinks by a tenth
// at every step without a gradient and ends there, where the processor is very slow; such numbers cannot change a weight.

struct P { double *p, *m, *v; int n; Vec g; void zero() { std::fill(g.begin(), g.end(), 0.0); } };          // one array of weights
static P mk(double **t, int k, int i, int n) { P q; q.p = t[i]; q.m = t[k + i]; q.v = t[2 * k + i]; q.n = n; q.g.assign(n, 0.0); return q; }

static void adam(std::vector<P *> &ps, long long &t, double lr) {                                             // nn.Adam.step
    ++t;
    const double b1 = 0.9, b2 = 0.999, eps = 1e-8, c1 = 1.0 - b1, c2 = 1.0 - b2, B1 = 1.0 - std::pow(b1, (double)t), B2 = 1.0 - std::pow(b2, (double)t);
    for (P *q : ps) {
        double *R p = q->p, *R m = q->m, *R v = q->v; const double *R g = q->g.data(); const int n = q->n;
#pragma omp simd
        for (int i = 0; i < n; i++) {
            m[i] = m[i] * b1 + c1 * g[i];
            v[i] = v[i] * b2 + c2 * (g[i] * g[i]);
            p[i] -= lr * (m[i] / B1) / (std::sqrt(v[i] / B2) + eps);
        }
    }
}
static inline void addvm(const double *R x, const double *R W, int ni, int no, double *R y) {                 // y += x @ W
    for (int i = 0; i < ni; i++) { const double xi = x[i], *R w = W + (size_t)i * no;
#pragma omp simd
        for (int j = 0; j < no; j++) y[j] += xi * w[j]; }
}
static inline void vm(const double *x, const double *W, int ni, int no, double *y) { std::fill(y, y + no, 0.0); addvm(x, W, ni, no, y); }
static inline void add(double *R y, const double *R b, int n) { for (int j = 0; j < n; j++) y[j] += b[j]; }
static inline void lin(const P &W, const P &b, const double *x, int ni, int no, double *y) { vm(x, W.p, ni, no, y); add(y, b.p, no); }
static inline void addmv(const double *R d, const double *R W, int ni, int no, double *R o) {                 // o += d @ W.T
    for (int i = 0; i < ni; i++) { double s = 0; const double *R w = W + (size_t)i * no;
#pragma omp simd reduction(+ : s)
        for (int j = 0; j < no; j++) s += d[j] * w[j];
        o[i] += s; }
}
static inline void back(P &W, P &b, const double *R x, const double *R d, int ni, int no) {                   // the gradients of Linear.backward
    for (int i = 0; i < ni; i++) { const double xi = x[i]; double *R g = W.g.data() + (size_t)i * no;
#pragma omp simd
        for (int j = 0; j < no; j++) g[j] += xi * d[j]; }
    add(b.g.data(), d, no);
}
static inline double sig(double a) { if (a >= 0) return 1.0 / (1.0 + std::exp(-a)); const double e = std::exp(a); return e / (1.0 + e); }
static inline double dot(const double *a, const double *b, int n) { double s = 0; for (int i = 0; i < n; i++) s += a[i] * b[i]; return s; }

struct Net {                                                                                                  // MLP([a, h, o])
    P W0, b0, W1, b1; int a, h, o; Vec x, t, d; std::vector<P *> ps; long long step = 0;
    void init(double **q, int a_, int h_, int o_) { a = a_; h = h_; o = o_; W0 = mk(q, 4, 0, a * h); b0 = mk(q, 4, 1, h); W1 = mk(q, 4, 2, h * o); b1 = mk(q, 4, 3, o); x.assign(a, 0); t.assign(h, 0); d.assign(h, 0); ps = {&W0, &b0, &W1, &b1}; }
    void zero() { for (P *p : ps) p->zero(); }
    void fwd(const double *in, double *out) { std::copy(in, in + a, x.begin()); lin(W0, b0, in, a, h, t.data()); for (double &u : t) u = std::tanh(u); lin(W1, b1, t.data(), h, o, out); }
    void bwd(const double *dy, double *dx) { back(W1, b1, t.data(), dy, h, o); std::fill(d.begin(), d.end(), 0.0); addmv(dy, W1.p, h, o, d.data()); for (int i = 0; i < h; i++) d[i] *= 1.0 - t[i] * t[i];
        back(W0, b0, x.data(), d.data(), a, h); if (dx) { std::fill(dx, dx + a, 0.0); addmv(d.data(), W0.p, a, h, dx); } }
};
struct Fac {                                                                                                  // lin_z, lin_a, lin_o, lin_s (ActionModel, _ActionHead)
    P q[8]; int Z, A, F, O; Vec zl, al, f, za, df, dz, da; std::vector<P *> ps; long long step = 0;
    void init(double **t, int Z_, int A_, int F_, int O_) { Z = Z_; A = A_; F = F_; O = O_; const int n[8] = {Z * F, F, A * F, F, F * O, O, (Z + A) * O, O};
        for (int i = 0; i < 8; i++) { q[i] = mk(t, 8, i, n[i]); ps.push_back(&q[i]); } for (Vec *v : {&zl, &al, &f, &df, &dz, &da}) v->assign(F, 0); za.assign(Z + A, 0); }
    void zero() { for (P *p : ps) p->zero(); }
    void factors(const double *z, const double *a) { std::copy(z, z + Z, za.begin()); std::copy(a, a + A, za.begin() + Z); lin(q[0], q[1], z, Z, F, zl.data()); lin(q[2], q[3], a, A, F, al.data()); for (int i = 0; i < F; i++) f[i] = zl[i] * al[i]; }
    void out(double *y) { Vec s(O); lin(q[4], q[5], f.data(), F, O, y); lin(q[6], q[7], za.data(), Z + A, O, s.data()); add(y, s.data(), O); }
    void outback(const double *d) { std::fill(df.begin(), df.end(), 0.0); back(q[4], q[5], f.data(), d, F, O); addmv(d, q[4].p, F, O, df.data()); back(q[6], q[7], za.data(), d, Z + A, O); }
    void facback() { for (int i = 0; i < F; i++) { dz[i] = df[i] * al[i]; da[i] = df[i] * zl[i]; } back(q[0], q[1], za.data(), dz.data(), Z, F); back(q[2], q[3], za.data() + Z, da.data(), A, F); }
};
struct Tape { Vec x, h, r, z, n; };
static void gru(double *const *w, int I, int H, const double *x, const double *h, double *out, Tape *tp) {   // GRU.step, _gru_cell; w: W_z U_z b_z W_r U_r b_r W_n U_n b_n
    double r[256], z[256], n[256], rh[256], s[256];
    auto part = [&](int k, const double *hh, double *y) { vm(x, w[k], I, H, y); vm(hh, w[k + 1], H, H, s); for (int j = 0; j < H; j++) y[j] = y[j] + s[j] + w[k + 2][j]; };
    part(3, h, r); for (int j = 0; j < H; j++) { r[j] = sig(r[j]); rh[j] = r[j] * h[j]; }
    part(0, h, z); for (int j = 0; j < H; j++) z[j] = sig(z[j]);
    part(6, rh, n); for (int j = 0; j < H; j++) n[j] = std::tanh(n[j]);
    if (tp) { tp->x.assign(x, x + I); tp->h.assign(h, h + H); tp->r.assign(r, r + H); tp->z.assign(z, z + H); tp->n.assign(n, n + H); }
    for (int j = 0; j < H; j++) out[j] = (1.0 - z[j]) * h[j] + z[j] * n[j];
}
struct Entry { Vec s, d, h, needs, s2, needs2; int prev, a, body; bool term; double pri; long long seq; };     // one replay step
struct Win { Vec s, d; int a; };
struct Body {
    int S, N, A; P inpW, inpb, emb; Net dec; double *slowW, *slowb; std::vector<P *> ps; long long step = 0;   // Adapter
    P on[2], sn[2]; std::vector<P *> hp; long long hstep = 0; Vec rel; std::vector<char> has;                  // NeedHead
    Fac *model = nullptr; Net *value = nullptr; Fac act; Net blind;                                                                                        // ProgressHeads
};
struct Core {
    int I, Z, Ad, F, bptt, cap, depth, topk, budget; double lr, slow, oldshare, scale, gamma;
    double *gp[9], *gs[9]; P g[9]; std::vector<P *> gps; long long gstep = 0; Fac model; Net value; std::vector<Body *> bodies;
    std::vector<Win> win; Vec h0;
    std::vector<Entry> pool; std::vector<int> freel, recent; size_t head = 0; std::vector<int> heap; long long seq = 0;   // recent: queue from `head`
    std::vector<int> relM, relV;                                                                               // only counted, never read: how often moment `seq` was relived by the model, by Value
    std::vector<int> where, picked; int even = 0; long long turn = 0; bool fresh = false;                                                  // where: moment `seq` -> its place in the store; the two ways of reliving
    bool life = false; double alpha = 0, beta = 0, eps = 0, err = 0, dial = -1; long long first = 0, gap0 = 0, gap1 = 0; bool skip = false; size_t leaves = 0; Vec tree, note, relW, weights;    // whole life: note = p of every moment; tree = sums of p^alpha, moment i at leaves + i
    void leaf(size_t i, double v) { size_t k = leaves + i; tree[k] = v; for (k >>= 1; k; k >>= 1) tree[k] = tree[2 * k] + tree[2 * k + 1]; }
    void mark(size_t i, double e) { note[i] = e + eps; leaf(i, std::pow(note[i], alpha)); }
    void grow() { const size_t n = leaves ? 2 * leaves : 1024; Vec t(2 * n, 0.0); for (size_t i = 0; i < leaves; i++) t[n + i] = tree[leaves + i]; for (size_t k = n - 1; k; k--) t[k] = t[2 * k] + t[2 * k + 1]; tree.swap(t); leaves = n; }
    size_t find(double &v) const { size_t k = 1; while (k < leaves) { const double l = tree[2 * k]; if ((v < l && l > 0) || tree[2 * k + 1] <= 0) k = 2 * k; else { v -= l; k = 2 * k + 1; } } return k - leaves; }
    Vec z, za; int pb = 0;                                                                                     // kept from learn1 to learn2
    size_t nrec() const { return recent.size() - head; }
    bool less(int a, int b) const { const Entry &x = pool[a], &y = pool[b]; return x.pri < y.pri || (x.pri == y.pri && x.seq < y.seq); }
    void down(size_t start, size_t pos) { const int it = heap[pos]; while (pos > start) { const size_t par = (pos - 1) >> 1; if (!less(it, heap[par])) break; heap[pos] = heap[par]; pos = par; } heap[pos] = it; }   // heapq
    void push(int e) { heap.push_back(e); down(0, heap.size() - 1); }
    int pop() { const int last = heap.back(); heap.pop_back(); if (heap.empty()) return last; const int ret = heap[0]; heap[0] = last;
        size_t pos = 0, c = 1; const size_t end = heap.size(); while (c < end) { if (c + 1 < end && !less(heap[c], heap[c + 1])) c++; heap[pos] = heap[c]; pos = c; c = 2 * pos + 1; } heap[pos] = last; down(0, pos); return ret; }
    int whole(size_t i) const { return i < nrec() ? recent[head + i] : heap[i - nrec()]; }
};

static void code(const Core &c, const Body &b, const double *W, const double *bb, double *const *w, const double *s, int prev, const double *d, const double *h, double *out, Tape *tp) {   // Encoder.peek / code_slow
    double in[512], x[256]; std::copy(s, s + b.S, in); std::copy(d, d + b.N, in + b.S); vm(in, W, b.S + b.N, c.I, x); add(x, bb, c.I);
    for (int j = 0; j < c.Ad; j++) x[c.I + j] = prev < 0 ? 0.0 : b.emb.p[prev * c.Ad + j];
    gru(w, c.I + c.Ad, c.Z, x, h, out, tp);
}
static void peek(const Core &c, const Body &b, const double *s, int prev, const double *d, const double *h, double *out, Tape *tp = nullptr) { code(c, b, b.inpW.p, b.inpb.p, c.gp, s, prev, d, h, out, tp); }

static double learn_window(Core &c, Body &b) {                                                                // Encoder._window_grads, _learn_window
    const int n = (int)c.win.size(), Z = c.Z, O = b.S + b.N, X = c.I + c.Ad; std::vector<Tape> tp(n); std::vector<Vec> hs(n, Vec(Z)), dh(n, Vec(Z, 0.0)); Vec h = c.h0, pred(O), d(O), in(O); double loss = 0;
    for (P *p : c.gps) p->zero(); for (P *p : b.ps) p->zero();
    for (int i = 0; i < n; i++) { peek(c, b, c.win[i].s.data(), c.win[i].a, c.win[i].d.data(), h.data(), hs[i].data(), &tp[i]); h = hs[i]; }
    for (int i = 0; i + 1 < n; i++) { b.dec.fwd(hs[i].data(), pred.data()); for (int j = 0; j < O; j++) d[j] = pred[j] - (j < b.S ? c.win[i + 1].s[j] : c.win[i + 1].d[j - b.S]);
        loss += dot(d.data(), d.data(), O) / O; const double k = 2.0 / ((double)O * (n - 1)); for (double &u : d) u *= k; b.dec.bwd(d.data(), dh[i].data()); }
    Vec carry(Z, 0.0), prev(Z), dn(Z), dz(Z), da(Z), rh(Z), drh(Z), dr(Z), t(Z), dx(X);
    for (int i = n - 1; i >= 0; i--) { const Tape &e = tp[i]; std::fill(dx.begin(), dx.end(), 0.0);
        for (int j = 0; j < Z; j++) { t[j] = dh[i][j] + carry[j]; dn[j] = t[j] * e.z[j]; dz[j] = t[j] * (e.n[j] - e.h[j]); prev[j] = t[j] * (1.0 - e.z[j]); da[j] = dn[j] * (1.0 - e.n[j] * e.n[j]); rh[j] = e.r[j] * e.h[j]; }
        auto part = [&](int k, const Vec &hh, Vec *dhh) { back(c.g[k], c.g[k + 2], e.x.data(), da.data(), X, Z); const double *hp = hh.data(); double *G = c.g[k + 1].g.data(); for (int a = 0; a < Z; a++) for (int j = 0; j < Z; j++) G[a * Z + j] += hp[a] * da[j];
            addmv(da.data(), c.gp[k], X, Z, dx.data()); addmv(da.data(), c.gp[k + 1], Z, Z, dhh->data()); };
        std::fill(drh.begin(), drh.end(), 0.0); part(6, rh, &drh); for (int j = 0; j < Z; j++) { dr[j] = drh[j] * e.h[j]; prev[j] += drh[j] * e.r[j]; da[j] = dz[j] * e.z[j] * (1.0 - e.z[j]); }
        part(0, e.h, &prev); for (int j = 0; j < Z; j++) da[j] = dr[j] * e.r[j] * (1.0 - e.r[j]);
        part(3, e.h, &prev); carry = prev;
        std::copy(c.win[i].s.begin(), c.win[i].s.end(), in.begin()); std::copy(c.win[i].d.begin(), c.win[i].d.end(), in.begin() + b.S); back(b.inpW, b.inpb, in.data(), dx.data(), O, c.I);
        if (c.win[i].a >= 0) for (int j = 0; j < c.Ad; j++) b.emb.g[c.win[i].a * c.Ad + j] += dx[c.I + j]; }
    adam(c.gps, c.gstep, c.lr); adam(b.ps, b.step, c.lr); c.win.clear(); return n > 1 ? loss / (n - 1) : 0.0;
}
static double model_learn(Core &c, Body &b, const double *z, int a, const double *zt, const double *dt, double weight = 1.0) {      // ActionModel.learn
    Fac &m = *b.model; const int Z = c.Z, N = b.N, F = m.F, S = Z + c.Ad; double zn[256], dn[64], s[64]; for (P *p : m.ps) p->zero(); for (P *p : b.hp) p->zero();
    m.factors(z, b.emb.p + a * c.Ad); m.out(zn); lin(b.on[0], b.on[1], m.f.data(), F, N, dn); lin(b.sn[0], b.sn[1], m.za.data(), S, N, s); add(dn, s, N);
    for (int j = 0; j < Z; j++) zn[j] -= zt[j]; for (int j = 0; j < N; j++) dn[j] -= dt[j];
    const double err = (dot(zn, zn, Z) + dot(dn, dn, N)) / (Z + N), k = weight * 2.0 / (Z + N); for (int j = 0; j < Z; j++) zn[j] *= k; for (int j = 0; j < N; j++) dn[j] *= k;
    m.outback(zn); back(b.on[0], b.on[1], m.f.data(), dn, F, N); addmv(dn, b.on[0].p, F, N, m.df.data()); back(b.sn[0], b.sn[1], m.za.data(), dn, S, N); m.facback();
    adam(m.ps, m.step, c.lr); adam(b.hp, b.hstep, c.lr); b.rel[a] = b.has[a] ? 0.98 * b.rel[a] + 0.02 * err : err; b.has[a] = 1; return err;
}
static void td(Core &c, Body &b, const double *z, double r, const double *zn, bool term) { Net &V = *b.value;                              // Value.td_update
    double v = 0, p = 0; if (!term) V.fwd(zn, &v); const double target = r + c.gamma * v; V.zero(); V.fwd(z, &p); const double d = -(target - p); V.bwd(&d, nullptr); adam(V.ps, V.step, c.lr);
}

API Core *pb_new(const int *i, const double *d, double **g, double **gslow, double **mo, double **va) {
    Core *c = new Core; c->I = i[0]; c->Z = i[1]; c->Ad = i[2]; c->F = i[3]; c->bptt = i[4]; c->cap = i[5]; c->depth = i[6]; c->topk = i[7]; c->budget = i[8]; c->lr = d[0]; c->slow = d[1]; c->oldshare = d[2]; c->scale = d[3]; c->gamma = d[4];
    const int X = c->I + c->Ad, Z = c->Z, n[3] = {X * Z, Z * Z, Z}; for (int k = 0; k < 9; k++) { c->g[k] = mk(g, 9, k, n[k % 3]); c->gp[k] = g[k]; c->gs[k] = gslow[k]; c->gps.push_back(&c->g[k]); }
    c->model.init(mo, Z, c->Ad, c->F, Z); c->value.init(va, Z, c->F, 1); return c;
}
API void pb_free(Core *c) { for (Body *b : c->bodies) { if (b->model != &c->model) { delete b->model; delete b->value; } delete b; } delete c; }
API int pb_body(Core *c, int S, int N, int A, double **ad, double **slow, double **hd, double **ha, double **hb) {
    Body *b = new Body; b->S = S; b->N = N; b->A = A; const int O = S + N; b->inpW = mk(ad, 7, 0, O * c->I); b->inpb = mk(ad, 7, 1, c->I); b->emb = mk(ad, 7, 2, A * c->Ad);
    double *q[12]; for (int k = 0; k < 4; k++) for (int j = 0; j < 3; j++) q[j * 4 + k] = ad[j * 7 + 3 + k]; b->dec.init(q, c->Z, c->F, O); b->slowW = slow[0]; b->slowb = slow[1];
    b->ps = {&b->inpW, &b->inpb, &b->emb, &b->dec.W0, &b->dec.b0, &b->dec.W1, &b->dec.b1};
    b->model = &c->model; b->value = &c->value; b->on[0] = mk(hd, 4, 0, c->model.F * N); b->on[1] = mk(hd, 4, 1, N); b->sn[0] = mk(hd, 4, 2, (c->Z + c->Ad) * N); b->sn[1] = mk(hd, 4, 3, N); b->hp = {&b->on[0], &b->on[1], &b->sn[0], &b->sn[1]}; b->rel.assign(A, 0); b->has.assign(A, 0);
    b->act.init(ha, c->Z, c->Ad, c->F, O); b->blind.init(hb, c->Z, c->F, O); c->bodies.push_back(b); return (int)c->bodies.size() - 1;
}
API void pb_own(Core *c, int body, double **mo, double **va) { Body &b = *c->bodies[body]; b.model = new Fac; b.model->init(mo, c->Z, c->Ad, c->model.F, c->Z); b.value = new Net; b.value->init(va, c->Z, c->model.F, 1); }
API void pb_ways(Core *c, int even, int fresh) { c->even = even; c->fresh = fresh != 0; }
API void pb_clear_window(Core *c) { c->win.clear(); }
API int pb_life(Core *c, double alpha, double beta, double eps) { if (c->seq) return 1; c->life = true; c->alpha = alpha; c->beta = beta; c->eps = eps; c->cap = 2000000000; return 0; }
// the scorer's moment number u (evenly 0 to W - 1) under the dial: the part `dial` of them comes evenly from the whole life, the rest evenly from the last 500 moments
static long long over(const Core &c, long long i) { return i >= c.gap0 ? i + (c.gap1 - c.gap0) : i; }            // moment i of those he still has -> its number
static bool lost(const Core &c, long long i) { return i >= c.gap0 && i < c.gap1; }
static long long dialled(const Core &c, int64_t u, size_t W) {
    if (c.skip) { const long long i = c.first + std::min<long long>((long long)W - 1, (long long)u); return lost(c, i) ? -1 : i; }          // drawn as if he still had them all; a lost one is passed over
    const long long H = (long long)W - (c.gap1 - c.gap0);                                                       // H: how many he still has
    const long long last = std::min<long long>(500, (long long)W); const double v = (u + 0.5) / (double)W;
    if (v < c.dial) return over(c, c.first + std::min<long long>(H - 1, (long long)(v / c.dial * H)));
    return c.seq - last + std::min<long long>(last - 1, (long long)((v - c.dial) / (1.0 - c.dial) * last));
}
API void pb_dial(Core *c, double share) { c->dial = share; }
API int pb_gap(Core *c, int64_t a, int64_t b) { if (c->dial < 1 || c->even != 4 || a < c->first || b < a || b > c->seq) return 1; c->gap0 = a; c->gap1 = b; return 0; }   // only for one who relives his whole life evenly
API void pb_skip(Core *c, int on) { c->skip = on != 0; }                                                        // with a gap: he draws as if he still had all his moments, and a lost one is passed over, so the others are relived exactly as often as before
API int pb_swap(Core *c, Core *d, int64_t a, int64_t b) {                                                       // two copies exchange their moments a to b (without b); all else stays with each
    if (!c->life || !d->life || a < 0 || b < a || b > c->seq || b > d->seq || a < c->first || a < d->first || c->bodies.size() != d->bodies.size()) return 1;
    for (int64_t i = a; i < b; i++) { if (c->pool[i].seq != i || d->pool[i].seq != i || c->pool[i].body != d->pool[i].body) return 2; std::swap(c->pool[i], d->pool[i]); const double x = c->note[i], y = d->note[i]; c->note[i] = y; d->note[i] = x; c->leaf(i, std::pow(y, c->alpha)); d->leaf(i, std::pow(x, d->alpha)); }
    return 0;
}
API int pb_moment(Core *c, int64_t i, double *needs, double *needs2, int *a) { if (i < 0 || i >= c->seq || !c->life) return 0; const Entry &e = c->pool[i]; std::copy(e.needs.begin(), e.needs.end(), needs); std::copy(e.needs2.begin(), e.needs2.end(), needs2); a[0] = e.a; a[1] = e.term; return (int)e.needs.size(); }   // read-only: what he keeps of moment i
API void pb_from(Core *c, int64_t first) { for (long long i = c->first; i < first; i++) c->leaf((size_t)i, 0.0); c->first = first; }
API int pb_copy(Core *d, const Core *s, int memory) {                                                          // everything but the arrays of weights; without `memory` only for an exam, he cannot learn
    if (d->bodies.size() != s->bodies.size()) return 1;
    auto net = [](Net &a, const Net &b) { a.step = b.step; }; auto fac = [](Fac &a, const Fac &b) { a.step = b.step; };
    d->cap = s->cap; d->gstep = s->gstep; fac(d->model, s->model); net(d->value, s->value); d->win = s->win; d->h0 = s->h0; d->even = s->even; d->turn = s->turn; d->fresh = s->fresh; d->z = s->z; d->za = s->za; d->pb = s->pb;
    d->life = s->life; d->alpha = s->alpha; d->beta = s->beta; d->eps = s->eps; d->err = s->err; d->dial = s->dial; d->gap0 = s->gap0; d->gap1 = s->gap1; d->skip = s->skip;
    for (size_t i = 0; i < s->bodies.size(); i++) { Body &a = *d->bodies[i]; const Body &b = *s->bodies[i]; if (a.S != b.S || a.N != b.N || a.A != b.A || (a.model == &d->model) != (b.model == &s->model)) return 2;
        a.step = b.step; a.hstep = b.hstep; a.rel = b.rel; a.has = b.has; fac(a.act, b.act); net(a.blind, b.blind); fac(*a.model, *b.model); net(*a.value, *b.value); }
    if (memory) { d->pool = s->pool; d->freel = s->freel; d->recent = s->recent; d->head = s->head; d->heap = s->heap; d->seq = s->seq; d->relM = s->relM; d->relV = s->relV; d->where = s->where; d->picked = s->picked;
        d->first = s->first; d->leaves = s->leaves; d->tree = s->tree; d->note = s->note; d->relW = s->relW; d->weights = s->weights; }
    return 0;
}
API int64_t pb_notes(Core *c, double *note, double *relw) { if (note) { std::copy(c->note.begin(), c->note.end(), note); std::copy(c->relW.begin(), c->relW.end(), relw); } return (int64_t)c->note.size(); }   // read-only: p of every moment, and the summed weights with which it was relived
API int pb_weights(Core *c, double *w) { std::copy(c->weights.begin(), c->weights.end(), w); return (int)c->weights.size(); }                                                                                 // read-only: the weights of the moments he relived last
API double pb_act(Core *c, int body, int train, int prev, const double *s, const double *d, const double *h, const double *hs, double *hn, double *hsn) {   // Encoder.step, code_slow
    Flush fz;
    Body &b = *c->bodies[body]; double loss = -1; if (c->win.empty()) c->h0.assign(h, h + c->Z); peek(*c, b, s, prev, d, h, hn); c->win.push_back({Vec(s, s + b.S), Vec(d, d + b.N), prev});
    if (train && (int)c->win.size() >= c->bptt) loss = learn_window(*c, b); if (!train) c->win.clear();
    code(*c, b, b.slowW, b.slowb, c->gs, s, prev, d, hs, hsn, nullptr); return loss;
}
struct Node { double z[128], n[16], acc, score; int first, depth; };
API int pb_plan(Core *c, int body, const double *z, const double *needs, const double *bonus, double *best) {   // imagine.plan, all but the draw among equals
    Flush fz;
    Body &b = *c->bodies[body]; Fac &m = *b.model; const int Z = c->Z, F = m.F, N = b.N, A = b.A, Ad = c->Ad; int calls = 0; Vec al(A * F), zl(F), sz(Z), sn(N), f(F); std::vector<Node> fr, ch;
    for (int a = 0; a < A; a++) lin(m.q[2], m.q[3], b.emb.p + a * Ad, Ad, F, &al[a * F]);
    auto expand = [&](const double *pz, const double *pn, int first, int depth, double acc, std::vector<Node> &to) -> bool {
        lin(m.q[0], m.q[1], pz, Z, F, zl.data()); vm(pz, m.q[6].p, Z, Z, sz.data()); vm(pz, b.sn[0].p, Z, N, sn.data());
        for (int a = 0; a < A; a++) { if (calls >= c->budget) return true; const double *e = b.emb.p + a * Ad; Node k; double t[128], u[16], dn[16], v; for (int i = 0; i < F; i++) f[i] = zl[i] * al[a * F + i];
            lin(m.q[4], m.q[5], f.data(), F, Z, k.z); std::copy(sz.begin(), sz.end(), t); addvm(e, m.q[6].p + Z * Z, Ad, Z, t); add(t, m.q[7].p, Z); add(k.z, t, Z);
            lin(b.on[0], b.on[1], f.data(), F, N, dn); std::copy(sn.begin(), sn.end(), u); addvm(e, b.sn[0].p + Z * N, Ad, N, u); add(u, b.sn[1].p, N); add(dn, u, N);
            for (int i = 0; i < N; i++) k.n[i] = std::min(std::max(pn[i] + dn[i], 0.0), 1.0);
            k.first = first < 0 ? a : first; k.depth = depth + 1; k.acc = acc + std::pow(c->gamma, depth) * (c->scale * (dot(pn, pn, N) - dot(k.n, k.n, N))); b.value->fwd(k.z, &v);
            k.score = k.acc + bonus[k.first] + std::pow(c->gamma, k.depth) * v; calls++; if (first < 0 || k.score > best[k.first]) best[k.first] = k.score; to.push_back(k); }
        return false; };
    auto top = [&](std::vector<Node> &v) { std::stable_sort(v.begin(), v.end(), [](const Node &x, const Node &y) { return x.score > y.score; }); if ((int)v.size() > c->topk) v.resize(c->topk); };
    expand(z, needs, -1, 0, 0.0, fr); top(fr);
    for (int d = 1; d < c->depth && calls < c->budget && !fr.empty(); d++) { ch.clear(); for (const Node &p : fr) if (expand(p.z, p.n, p.first, p.depth, p.acc, ch)) break; top(ch); fr.swap(ch); }
    return calls;
}
API void pb_learn1(Core *c, int body, int a, const double *z, const double *s2, const double *dneeds, double *zafter, double *errs) {   // peek, ActionModel.learn, ProgressHeads.learn
    Flush fz;
    Body &b = *c->bodies[body]; const int O = b.S + b.N; c->pb = body; c->z.assign(z, z + c->Z); peek(*c, b, s2, a, dneeds, z, zafter); c->za.assign(zafter, zafter + c->Z); errs[0] = c->err = model_learn(*c, b, z, a, zafter, dneeds);
    Vec t(O), y(O); std::copy(s2, s2 + b.S, t.begin()); std::copy(dneeds, dneeds + b.N, t.begin() + b.S);
    b.act.zero(); b.act.factors(z, b.emb.p + a * c->Ad); b.act.out(y.data()); for (int j = 0; j < O; j++) y[j] -= t[j]; errs[1] = dot(y.data(), y.data(), O) / O; for (double &u : y) u *= 2.0 / O; b.act.outback(y.data()); b.act.facback();
    b.blind.zero(); b.blind.fwd(z, y.data()); for (int j = 0; j < O; j++) y[j] -= t[j]; errs[2] = dot(y.data(), y.data(), O) / O; for (double &u : y) u *= 2.0 / O; b.blind.bwd(y.data(), nullptr);
    adam(b.act.ps, b.act.step, c->lr); adam(b.blind.ps, b.blind.step, c->lr);
}
API void pb_learn2(Core *c, int a, int prev, int term, double r, double pri, const double *s, const double *d, const double *h, const double *n, const double *s2, const double *n2, int64_t *sizes) {   // Value.td_update, Replay.add
    Flush fz;
    Body &b = *c->bodies[c->pb]; td(*c, b, c->z.data(), r, c->za.data(), term != 0); int e;
    if ((int)(c->nrec() + c->heap.size()) >= c->cap) { if (!c->heap.empty()) c->freel.push_back(c->pop()); else c->freel.push_back(c->recent[c->head++]); }
    if (c->freel.empty()) { e = (int)c->pool.size(); c->pool.emplace_back(); } else { e = c->freel.back(); c->freel.pop_back(); }
    Entry &x = c->pool[e]; x.s.assign(s, s + b.S); x.d.assign(d, d + b.N); x.h.assign(h, h + c->Z); x.needs.assign(n, n + b.N); x.s2.assign(s2, s2 + b.S); x.needs2.assign(n2, n2 + b.N); x.prev = prev; x.a = a; x.body = c->pb; x.term = term != 0; x.pri = pri; x.seq = c->seq++; c->relM.push_back(0); c->relV.push_back(0); c->where.push_back(e);
    c->recent.push_back(e); if (c->nrec() > 500) c->push(c->recent[c->head++]); if (c->head > 4096) { c->recent.erase(c->recent.begin(), c->recent.begin() + c->head); c->head = 0; }
    if (c->life) { const size_t i = (size_t)x.seq; if (i >= c->leaves) c->grow(); c->note.push_back(0); c->relW.push_back(0); c->mark(i, c->err); sizes[1] = (int64_t)(c->seq - c->first); sizes[0] = std::min<int64_t>(500, sizes[1]); return; }   // never full: moment i is at place i
    sizes[0] = (int64_t)c->nrec(); sizes[1] = (int64_t)(c->nrec() + c->heap.size());
}
API int64_t pb_memory(Core *c, int *m, int *v, uint8_t *kept) {                                              // read-only: per moment ever lived, how often it was relived, and whether he still has it
    if (m) { std::copy(c->relM.begin(), c->relM.end(), m); std::copy(c->relV.begin(), c->relV.end(), v); std::fill(kept, kept + c->seq, 0); for (size_t i = 0; i < c->nrec() + c->heap.size(); i++) kept[c->pool[c->whole(i)].seq] = 1; }
    return c->seq;
}
API void pb_learn3(Core *c, int n, const uint8_t *old, const double *u, const int64_t *rec, const int64_t *uni) {   // Replay.sample and sample_uniform (drawn in Python), their updates, update_slow
    Flush fz;
    const size_t W = c->life ? (size_t)(c->seq - c->first) : c->nrec() + c->heap.size(); c->weights.assign(n, 1.0); Vec cum; std::vector<int> pick(n); int io = 0, ir = 0; Vec zt(c->Z), z1(c->Z), dn(64);
    // even = 3: `here` adds up the surprise of the moments of the body he is in; `away`: is a moment of another body among his memories?
    Vec here; bool away = false;
    if (c->even == 3) { here.resize(W); double s = 0; for (size_t k = 0; k < W; k++) { const Entry &e = c->pool[c->whole(k)]; if (e.body == c->pb) s += e.pri; else away = true; here[k] = s; } }
    if (c->life) { const int lo = (int)c->first, now = (int)(c->seq - std::min<long long>(500, (long long)W)); double top = 0; for (int i = 0; i < n; i++) { if (!old[i]) { pick[i] = now + (int)rec[ir++]; continue; }
            if (c->even == 4 && c->skip) { const long long m = lo + (long long)std::min(W - 1, (size_t)(u[io++] * W)); pick[i] = lost(*c, m) ? -1 : (int)m; continue; }
            if (c->even == 4) { const size_t H = W - (size_t)(c->gap1 - c->gap0); pick[i] = (int)over(*c, lo + (long long)std::min(H - 1, (size_t)(u[io++] * H))); continue; }
            double v = u[io++] * c->tree[1]; pick[i] = (int)c->find(v); const double q = c->tree[c->leaves + pick[i]]; c->weights[i] = std::pow((double)W * (q / c->tree[1]), -c->beta); top = std::max(top, c->weights[i]);
            if (c->even == 6) pick[i] = lo + (int)std::min(W - 1, (size_t)(v / q * W)); }                       // surprise shuffled: what is left of the dice picks any moment evenly; the weight stays
        if (top > 0) for (int i = 0; i < n; i++) if (old[i]) c->weights[i] /= top; }
    else for (int i = 0; i < n; i++) { if (!old[i]) { pick[i] = c->recent[c->head + rec[ir++]]; continue; }
        if (c->even == 1 || (c->even == 2 && c->turn++ % 2 == 0)) { pick[i] = c->whole(std::min(W - 1, (size_t)(u[io++] * W))); continue; }
        if (c->even == 3) {
            if (c->turn++ % 2 == 0) { pick[i] = c->whole(std::min(W - 1, (size_t)(u[io++] * W))); continue; }
            double v = u[io++];
            if (away) { const size_t j = std::min(W - 1, (size_t)(v * W)); if (c->pool[c->whole(j)].body != c->pb) { pick[i] = c->whole(j); continue; } v = v * W - (double)j; }   // what is left of the dice is as even as before
            pick[i] = c->whole(std::min(W - 1, (size_t)(std::upper_bound(here.begin(), here.end(), v * here[W - 1]) - here.begin()))); continue; }
        if (cum.empty()) { cum.resize(W); double s = 0; for (size_t k = 0; k < W; k++) cum[k] = s += c->pool[c->whole(k)].pri; }
        pick[i] = c->whole(std::min(W - 1, (size_t)(std::upper_bound(cum.begin(), cum.end(), u[io++] * cum[W - 1]) - cum.begin()))); }
    c->picked.clear(); for (int i = 0; i < n; i++) if (pick[i] >= 0) c->picked.push_back((int)c->pool[pick[i]].seq);
    auto enc = [&](const Entry &e) -> Body & { Body &b = *c->bodies[e.body]; peek(*c, b, e.s.data(), e.prev, e.d.data(), e.h.data(), zt.data());
        if (c->fresh && e.seq + 1 < (long long)c->where.size()) { Entry &n = c->pool[c->where[e.seq + 1]]; if (n.seq == e.seq + 1 && n.body == e.body) n.h = zt; } for (int j = 0; j < b.N; j++) dn[j] = e.needs2[j] - e.needs[j]; peek(*c, b, e.s2.data(), e.a, dn.data(), zt.data(), z1.data()); return b; };
    for (int i = 0; i < n; i++) { if (pick[i] < 0) continue; const Entry &e = c->pool[pick[i]]; c->relM[e.seq]++; Body &b = enc(e); const double err = model_learn(*c, b, zt.data(), e.a, z1.data(), dn.data(), c->weights[i]); if (c->life) { c->mark((size_t)e.seq, err); c->relW[e.seq] += c->weights[i]; } }
    for (int i = 0; i < n; i++) { const int at = c->life ? (int)(c->dial < 0 ? c->first + uni[i] : dialled(*c, uni[i], W)) : c->whole((size_t)uni[i]); if (at < 0) continue; const Entry &e = c->pool[at]; c->relV[e.seq]++; Body &B = enc(e); const int N = B.N; td(*c, B, zt.data(), c->scale * (dot(e.needs.data(), e.needs.data(), N) - dot(e.needs2.data(), e.needs2.data(), N)), z1.data(), e.term); }
    Body &b = *c->bodies[c->pb]; const double k = c->slow, q = 1.0 - k; for (int i = 0; i < b.inpW.n; i++) b.slowW[i] = q * b.slowW[i] + k * b.inpW.p[i]; for (int i = 0; i < b.inpb.n; i++) b.slowb[i] = q * b.slowb[i] + k * b.inpb.p[i];
    for (int g = 0; g < 9; g++) for (int i = 0; i < c->g[g].n; i++) c->gs[g][i] = q * c->gs[g][i] + k * c->gp[g][i];
}
API int pb_store(Core *c, double *pri, int64_t *seq) { const size_t W = c->nrec() + c->heap.size(); if (pri) for (size_t i = 0; i < W; i++) { pri[i] = c->pool[c->whole(i)].pri; seq[i] = c->pool[c->whole(i)].seq; } return (int)W; }   // read-only: his store, in the order he draws from
API int pb_picked(Core *c, int64_t *seq) { std::copy(c->picked.begin(), c->picked.end(), seq); return (int)c->picked.size(); }                                                                                                       // read-only: the moments he relived last
