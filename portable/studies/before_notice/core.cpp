// MADE BY build_core.py (studies/before_notice): the engine below; two doors for us to read a rule and to put it back. Do not edit by hand.
//
// MADE BY build_core.py (studies/head): the engine below; his head when another rule takes over. Do not edit by hand.
//
// MADE BY build_core.py (studies/rest): the engine below; a rule he is not using can rest. Do not edit by hand.
//
// MADE BY build_core.py (studies/settle): the engine below; a fairer bar for an old rule, and senses that settle. Do not edit by hand.
//
// MADE BY build_core.py (studies/glance): the engine below; he knows a place again at first glance. Do not edit by hand.
//
// MADE BY build_core.py (studies/keep_rule): the engine below plus rules he can keep, trust less, revise or set aside. Do not edit by hand.
//
// MADE BY build_core.py (studies/wrong_rule): the engine below plus pb_since and pb_half. Do not edit by hand.
//
// MADE BY build_core.py (studies/come_home): the engine below plus pb_lesson. Do not edit by hand.
//
// STUDY COPY for "the cure for forgetting" (design/portable_brain/study_forgetting_cure_frozen.md). portable/fast/core.cpp plus four switches,
// all off by default: more cells in predictor and scorer (pb_cells), an own predictor and scorer for a body (pb_own), even reliving and
// refreshed inner states (pb_ways). With all of them off it is the engine of today's Bob.
//
// The portable brain's arithmetic in C++ (portable/fast/engine.py is the Python side). The same brain, only faster: every function
// follows its Python twin line by line (named beside it). What stays in Python: learning progress and situations, the worlds, the
// starting weights, every random draw. The weights are the Python agent's own numpy arrays, changed in place.
// Rows of a weight matrix are inputs: y = x @ W. Sums run in order, so results differ from numpy's only by rounding (about 1e-16).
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

static double BAR = 0.79, BAR0 = 0.79; static int LONG = 5, BACK = 0, EACH = 0; static int HEAD = 0; static int REST = 0; static int64_t TAUGHT[2] = {0, 0}; static int SETTLE = 0, STILL = 0, GLANCE = 0, REAL = 30, RECENT = 100;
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
    for (int i = 0; i < ni; i++) { const double xi = x[i], *R w = W + (size_t)i * no; if (xi == 0) continue;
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
    for (int i = 0; i < ni; i++) { const double xi = x[i]; double *R g = W.g.data() + (size_t)i * no; if (xi == 0) continue;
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
static void mixed(const Vec &W, const Vec &b, int Z, int G, int k, const double *z, Vec &out) {   // his picture, and behind it what the mixing cells make of it
    out.resize(Z + G); std::copy(z, z + Z, out.begin()); if (!G) return; double *g = out.data() + Z; vm(z, W.data(), Z, G, g); add(g, b.data(), G);
    if (!k) { for (int i = 0; i < G; i++) g[i] = std::tanh(g[i]); return; }
    Vec s(g, g + G); std::nth_element(s.begin(), s.begin() + (G - k), s.end()); const double cut = s[G - k]; for (int i = 0; i < G; i++) g[i] = std::max(g[i] - cut, 0.0); }
static void gru(double *const *w, int I, int H, const double *x, const double *h, double *out, Tape *tp) {   // GRU.step, _gru_cell; w: W_z U_z b_z W_r U_r b_r W_n U_n b_n
    double r[256], z[256], n[256], rh[256], s[256];
    auto part = [&](int k, const double *hh, double *y) { vm(x, w[k], I, H, y); vm(hh, w[k + 1], H, H, s); for (int j = 0; j < H; j++) y[j] = y[j] + s[j] + w[k + 2][j]; };
    part(3, h, r); for (int j = 0; j < H; j++) { r[j] = sig(r[j]); rh[j] = r[j] * h[j]; }
    part(0, h, z); for (int j = 0; j < H; j++) z[j] = sig(z[j]);
    part(6, rh, n); for (int j = 0; j < H; j++) n[j] = std::tanh(n[j]);
    if (tp) { tp->x.assign(x, x + I); tp->h.assign(h, h + H); tp->r.assign(r, r + H); tp->z.assign(z, z + H); tp->n.assign(n, n + H); }
    for (int j = 0; j < H; j++) out[j] = (1.0 - z[j]) * h[j] + z[j] * n[j];
}
struct Entry { Vec s, d, h, needs, s2, needs2; int prev, a, body; bool term; double pri; long long seq; char own = 1, feel = 1; int rule = 0; };     // one replay step
struct Win { Vec s, d; int a; bool feel; };
struct Rule { Fac *model = nullptr; Net *value = nullptr; P on[2], sn[2]; long long hstep = 0; Fac M; Net V; Vec w; bool held = false; };   // a rule that is set aside; the one in use lies in Body itself
struct Body {
    std::vector<Rule *> rules; int cur = 0;
    void swap(Rule &q) { std::swap(model, q.model); std::swap(value, q.value); for (int i = 0; i < 2; i++) { std::swap(on[i], q.on[i]); std::swap(sn[i], q.sn[i]); } std::swap(hstep, q.hstep); }
    void use(int r) { if (r == cur) return; swap(*rules[cur]); swap(*rules[r]); cur = r; }
    int S, N, A; P inpW, inpb, emb; Net dec; double *slowW, *slowb; std::vector<P *> ps; long long step = 0;   // Adapter
    P on[2], sn[2]; std::vector<P *> hp; long long hstep = 0; Vec rel; std::vector<char> has;                  // NeedHead
    Fac *model = nullptr; Net *value = nullptr; Fac act; Net blind;                                                                                        // ProgressHeads
};
struct Place { Vec head, slow; double heads = 0; Vec mu; double n = 0; std::vector<std::vector<char>> past; std::vector<char> worked; long long seen = -1000000000; };                     // past: rule by rule, the last 5 judged moments here
struct Judged { int place; long long seq = 0; std::vector<char> ok; };
struct Note { long long seq; int what, rule, place; };                                                        // 1 another rule fits again, 2 revised, 3 a separate rule, 4 another rule by the look of the place, 5 a rule fails in vain but there is no room for more
struct Core { int had = 0; int64_t times = 0; std::vector<Vec> heads, slows; std::vector<long long> written;
    std::vector<Place> places; Vec look; int at = -1, rule = 0; double moved = -1; std::vector<Judged> last; int doubt = 0; long long good = 0, dead = 0, judged = 0; std::vector<Note> notes; Vec ratio;
    int I, Z, Ad, F, bptt, cap, depth, topk, budget; double lr, slow, oldshare, scale, gamma;
    double *gp[9], *gs[9]; P g[9]; std::vector<P *> gps; long long gstep = 0; Fac model; Net value; std::vector<Body *> bodies;
    std::vector<Win> win; Vec h0;
    std::vector<Entry> pool; std::vector<int> freel, recent; size_t head = 0; std::vector<int> heap; long long seq = 0;   // recent: queue from `head`
    std::vector<int> relM, relV;                                                                               // only counted, never read: how often moment `seq` was relived by the model, by Value
    std::vector<int> where; bool even = false, fresh = false; bool see = false, food = false, guest = false; long long since = 0; bool half = false; int G = 0, gk = 0; bool gv = false; Vec gW, gb; bool gl = false; Vec gT, gG, gM, gV; P gP[2]; std::vector<P *> gPs; long long gst = 0;                                                  // where: moment `seq` -> its place in the store; the two ways of reliving
    Vec z, za; int pb = 0;                                                                                     // kept from learn1 to learn2
    size_t nrec() const { return recent.size() - head; }
    bool less(int a, int b) const { const Entry &x = pool[a], &y = pool[b]; if (x.own != y.own) return x.own < y.own; return x.pri < y.pri || (x.pri == y.pri && x.seq < y.seq); }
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
    for (int i = 0; i + 1 < n; i++) { b.dec.fwd(hs[i].data(), pred.data()); for (int j = 0; j < O; j++) d[j] = !c.win[i + 1].feel && j >= b.S ? 0.0 : pred[j] - (j < b.S ? c.win[i + 1].s[j] : c.win[i + 1].d[j - b.S]);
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
    if (!c.food && !STILL && !(SETTLE && b.rules.size() > 1)) { adam(c.gps, c.gstep, c.lr); adam(b.ps, b.step, c.lr); } c.win.clear(); return n > 1 ? loss / (n - 1) : 0.0;
}
static int WAY = 0, MOST = 8; static int ENOUGH = 4, FRESH = 4; static double RATE = 0.2, NEAR = 1.2, STRONG = 3;
static int born(Core &c, Body &b) {                                                                           // a copy of the rule in use, with all the optimiser knows about it
    Rule *q = new Rule; Fac &m = *b.model; Net &v = *b.value; std::vector<P *> from(m.ps); from.insert(from.end(), v.ps.begin(), v.ps.end()); from.insert(from.end(), b.hp.begin(), b.hp.end());
    size_t all = 0; for (P *p : from) all += 3 * (size_t)p->n; q->w.resize(all); double *to = q->w.data(), *t[48]; size_t first = 0;
    for (int part = 0, n; part < 3; part++) { n = part ? 4 : 8; double **u = t + (part == 0 ? 0 : part == 1 ? 24 : 36);
        for (int k = 0; k < 3; k++) for (int i = 0; i < n; i++) { P &p = *from[first + i]; const double *x = k == 0 ? p.p : k == 1 ? p.m : p.v; std::copy(x, x + p.n, to); u[k * n + i] = to; to += p.n; } first += n; }
    q->M.init(t, m.Z, m.A, m.F, m.O); q->M.step = m.step; q->V.init(t + 24, v.a, v.h, v.o); q->V.step = v.step; q->hstep = b.hstep; q->model = &q->M; q->value = &q->V;
    for (int i = 0; i < 2; i++) { q->on[i] = mk(t + 36, 4, i, b.on[i].n); q->sn[i] = mk(t + 36, 4, 2 + i, b.sn[i].n); }
    b.rules.push_back(q); return (int)b.rules.size() - 1;
}
static void where(Core &c, const Body &b, const double *s, bool learning) {                                   // his place, by the look of it
    if ((int)c.look.size() != b.S) c.look.assign(s, s + b.S); for (int i = 0; i < b.S; i++) c.look[i] += RATE * (s[i] - c.look[i]);
    double best = 1e300; int p = -1; for (size_t k = 0; k < c.places.size(); k++) { double d = 0; for (int i = 0; i < b.S; i++) { const double e = c.look[i] - c.places[k].mu[i]; d += e * e; } if (d < best) { best = d; p = (int)k; } }
    if (best > NEAR * NEAR) { p = -1; if (learning && c.places.size() < 50) { Place q; q.mu = c.look; c.places.push_back(q); p = (int)c.places.size() - 1;
        if (BACK) for (size_t i = c.last.size(); i-- > 0;) { Judged &j = c.last[i]; if (c.seq - j.seq > BACK || j.place == p) continue; Place &from = c.places[j.place], &to = c.places[p]; to.past.resize(std::max(to.past.size(), j.ok.size())); to.worked.resize(to.past.size(), 0);
            for (size_t r = 0; r < j.ok.size(); r++) { if (r < from.past.size() && !from.past[r].empty()) from.past[r].pop_back(); to.past[r].insert(to.past[r].begin(), j.ok[r]); } j.place = p; } } }
    if (p >= 0 && learning) { Place &q = c.places[p]; q.n = std::min(q.n + 1, 1000.0); for (int i = 0; i < b.S; i++) q.mu[i] += (c.look[i] - q.mu[i]) / q.n; }
    if (GLANCE && p >= 0 && c.places[p].n >= REAL) { best = 1e300; for (size_t k = 0; k < c.places.size(); k++) if (c.places[k].n >= REAL) { double d = 0; for (int i = 0; i < b.S; i++) { const double e = s[i] - c.places[k].mu[i]; d += e * e; } if (d < best) { best = d; p = (int)k; } } }
    c.at = p; if (learning && p >= 0) c.places[p].seen = c.seq;
}
static double trust(const Core &c, int place, int r) { if (place < 0) return -1; const Place &p = c.places[place]; if (r >= (int)p.past.size() || p.past[r].size() < 4) return -1; double k = 0; for (char x : p.past[r]) k += x; return k / p.past[r].size(); }   // -1 = not known here
static void lose(Core &c, int r, int place) { for (size_t i = 0; i < c.places.size(); i++) { const long long ago = c.seq - c.places[i].seen; if (!GLANCE || (int)i == place || (ago >= 0 && ago < RECENT)) if (r < (int)c.places[i].past.size()) c.places[i].past[r].clear(); } }   // his trust in it is gone everywhere, until it is right again
static void choose(Core &c, Body &b) {
    const double mine = trust(c, c.at, c.rule); if (mine >= 0.5) return; double best = mine < 0 ? BAR0 : BAR; int r = -1; for (int k = 0; k < (int)b.rules.size(); k++) { const double t = trust(c, c.at, k); if (t > best) { best = t; r = k; } }
    if (r >= 0 && r != c.rule) { if (mine >= 0 && c.places[c.at].worked[c.rule]) lose(c, c.rule, c.at); c.rule = r; c.doubt = 0; c.good = c.seq; c.notes.push_back({c.seq, 4, r, c.at}); }
}
static void give(Core &c, int from, int to, long long since) { for (long long q = since; q < c.seq; q++) { Entry &e = c.pool[c.where[q]]; if (e.seq == q && e.rule == from) e.rule = to; } }
static void judge(Core &c, Body &b, const double *z, int a, const double *dt) {
    const int Z = c.Z, N = b.N, S = Z + c.G + c.Ad; double nd = std::sqrt(dot(dt, dt, N)); const double was = c.moved; c.moved = was < 0 ? nd : was + 0.001 * (nd - was); if (was < 0 || nd <= STRONG * was || c.at < 0) return;
    Vec x; mixed(c.gW, c.gb, Z, c.G, c.gk, z, x); Place &p = c.places[c.at]; const int n = (int)b.rules.size(); p.past.resize(std::max((int)p.past.size(), n)); p.worked.resize(std::max((int)p.worked.size(), n), 0); Judged j; j.place = c.at; j.seq = c.seq; c.judged++;
    for (int r = 0; r < n; r++) { b.use(r); Fac &m = *b.model; double dn[64], s[64]; m.factors(x.data(), b.emb.p + a * c.Ad); lin(b.on[0], b.on[1], m.f.data(), m.F, N, dn); lin(b.sn[0], b.sn[1], m.za.data(), S, N, s);
        double e = 0, way = 0; for (int i = 0; i < N; i++) { const double y = dn[i] + s[i], k = y - dt[i]; e += k * k; way += y * dt[i]; } const char ok = way > 0; if (r == c.rule) { c.ratio.push_back((double)c.seq); c.ratio.push_back(std::sqrt(e) / nd); c.ratio.push_back(dt[0]); c.ratio.push_back(way / (nd * nd)); } j.ok.push_back(ok); std::vector<char> &h = p.past[r]; h.push_back(ok); if ((int)h.size() > LONG) h.erase(h.begin());
        int k = 0; for (char y : h) k += y; if (k >= 4 && k >= 0.79 * h.size()) { p.worked[r] = 1; b.rules[r]->held = true; } }
    b.use(c.rule); c.last.push_back(j); if (c.last.size() > 4) c.last.erase(c.last.begin()); c.doubt = j.ok[c.rule] ? std::max(0, c.doubt - 1) : std::min(ENOUGH, c.doubt + 1); if (!c.doubt) { c.good = c.seq + 1; return; }
    if (WAY > 2 || c.doubt < std::min(ENOUGH, FRESH) || !b.rules[c.rule]->held) return;
    int best = 2, r = -1; for (int k = 0; k < n; k++) { int y = 0; for (const Judged &q : c.last) y += k < (int)q.ok.size() && q.ok[k]; if (k != c.rule && y > best) { best = y; r = k; } }
    const int old = c.rule; int pl = c.at, most = 0; for (const Judged &q : c.last) { int y = 0; for (const Judged &o : c.last) y += o.place == q.place; if (y >= most) { most = y; pl = q.place; } }   // the place of most of the last four
    const bool here = old < (int)c.places[pl].worked.size() && c.places[pl].worked[old];
    if (c.doubt < (here ? ENOUGH : FRESH)) return;
    if (r >= 0) { give(c, old, r, c.good); c.rule = r; if (here) lose(c, old, pl); c.notes.push_back({c.seq, 1, r, pl}); }
    else if (WAY == 2 && here) {
        for (size_t i = 0; i < c.nrec() + c.heap.size(); i++) { Entry &e = c.pool[c.whole(i)]; if (e.rule == old && e.seq < c.good) { e.rule = -1; c.dead++; } }
        lose(c, old, pl); for (Place &q : c.places) if (old < (int)q.worked.size()) q.worked[old] = 0; b.rules[old]->held = false; c.notes.push_back({c.seq, 2, old, pl}); }
    else if (n < MOST) { r = born(c, b); if (here) lose(c, old, pl); give(c, old, r, c.good); c.rule = r; c.notes.push_back({c.seq, 3, r, pl}); }
    else c.notes.push_back({c.seq, 5, old, pl});
    c.doubt = 0; c.good = c.seq; b.use(c.rule);
}
static double model_learn(Core &c, Body &b, const double *z, int a, const double *zt, const double *dt, bool feel = true) {      // ActionModel.learn
    Fac &m = *b.model; const int Z = c.Z, N = b.N, F = m.F, S = Z + c.G + c.Ad; double zn[256], dn[64], s[64]; Vec pic; mixed(c.gW, c.gb, Z, c.G, c.gk, z, pic); z = pic.data(); for (P *p : m.ps) p->zero(); for (P *p : b.hp) p->zero();
    m.factors(z, b.emb.p + a * c.Ad); m.out(zn); lin(b.on[0], b.on[1], m.f.data(), F, N, dn); lin(b.sn[0], b.sn[1], m.za.data(), S, N, s); add(dn, s, N);
    for (int j = 0; j < Z; j++) zn[j] -= zt[j]; for (int j = 0; j < N; j++) dn[j] = feel ? dn[j] - dt[j] : 0.0;
    const double err = (dot(zn, zn, Z) + dot(dn, dn, N)) / (Z + N), k = 2.0 / (Z + N); for (int j = 0; j < Z; j++) zn[j] *= k; for (int j = 0; j < N; j++) dn[j] *= k;
    m.outback(zn); back(b.on[0], b.on[1], m.f.data(), dn, F, N); addmv(dn, b.on[0].p, F, N, m.df.data()); back(b.sn[0], b.sn[1], m.za.data(), dn, S, N); m.facback();
    if (c.gl) { const int G = c.G, ZG = Z + G; Vec di(ZG, 0.0); addmv(m.dz.data(), m.q[0].p, ZG, F, di.data()); addmv(zn, m.q[6].p, ZG, Z, di.data()); addmv(dn, b.sn[0].p, ZG, N, di.data()); for (int j = 0; j < G; j++) di[Z + j] *= 1.0 - pic[Z + j] * pic[Z + j]; for (P *p : c.gPs) p->zero(); back(c.gP[0], c.gP[1], pic.data(), di.data() + Z, Z, G); adam(c.gPs, c.gst, c.lr); }
    if (!c.food) adam(m.ps, m.step, c.lr); if (feel) adam(b.hp, b.hstep, c.lr); b.rel[a] = b.has[a] ? 0.98 * b.rel[a] + 0.02 * err : err; b.has[a] = 1; return err;
}
static void td(Core &c, Body &b, const double *z, double r, const double *zn, bool term) { Net &V = *b.value;                              // Value.td_update
    double v = 0, p = 0; Vec q1, q2; if (c.gv) { mixed(c.gW, c.gb, c.Z, c.G, c.gk, z, q1); mixed(c.gW, c.gb, c.Z, c.G, c.gk, zn, q2); z = q1.data(); zn = q2.data(); } if (!term) V.fwd(zn, &v); const double target = r + c.gamma * v; V.zero(); V.fwd(z, &p); const double d = -(target - p); V.bwd(&d, nullptr); adam(V.ps, V.step, c.lr);
}

static int ML = 0; API void pb_mix_learn(int on) { ML = on; }   // for the next brain: its cells learn (only with k = 0)
static int MG = 0, MK = 0, MV = 0; static Vec MW, MB;
static int FM = 0;                                                                                             // inner cells of predictor and scorer of the next brain; 0 = as in the settings
API void pb_cells(int n) { FM = n; }
API void pb_mix(int n, const double *W, const double *b, int k, int scorer) { MG = n; MK = k; MV = scorer; MW.assign(W, W + (n ? n * 24 : 0)); MB.assign(b, b + n); }   // for the next brain: n fixed cells; k = 0: all speak (tanh), else only the k strongest
API Core *pb_new(const int *i, const double *d, double **g, double **gslow, double **mo, double **va) {
    Core *c = new Core; c->I = i[0]; c->Z = i[1]; c->Ad = i[2]; c->F = i[3]; c->bptt = i[4]; c->cap = i[5]; c->depth = i[6]; c->topk = i[7]; c->budget = i[8]; c->lr = d[0]; c->slow = d[1]; c->oldshare = d[2]; c->scale = d[3]; c->gamma = d[4];
    const int X = c->I + c->Ad, Z = c->Z, n[3] = {X * Z, Z * Z, Z}; for (int k = 0; k < 9; k++) { c->g[k] = mk(g, 9, k, n[k % 3]); c->gp[k] = g[k]; c->gs[k] = gslow[k]; c->gps.push_back(&c->g[k]); }
    const int fm = FM ? FM : c->F; c->G = MG; c->gk = MK; c->gv = MV != 0; c->gW = MW; c->gb = MB; c->gl = ML && c->G; if (c->gl) { const int nW = Z * c->G, nb = c->G; c->gM.assign(nW + nb, 0.0); c->gV.assign(nW + nb, 0.0); for (int i = 0; i < 2; i++) { P &q = c->gP[i]; q.p = i ? c->gb.data() : c->gW.data(); q.m = c->gM.data() + (i ? nW : 0); q.v = c->gV.data() + (i ? nW : 0); q.n = i ? nb : nW; q.g.assign(q.n, 0.0); c->gPs.push_back(&q); } } c->model.init(mo, Z + c->G, c->Ad, fm, Z); c->value.init(va, Z + (c->gv ? c->G : 0), fm, 1); return c;
}
API void pb_free(Core *c) { for (Body *b : c->bodies) { b->use(0); for (Rule *q : b->rules) delete q; if (b->model != &c->model) { delete b->model; delete b->value; } delete b; } delete c; }
API int pb_body(Core *c, int S, int N, int A, double **ad, double **slow, double **hd, double **ha, double **hb) {
    Body *b = new Body; b->S = S; b->N = N; b->A = A; const int O = S + N; b->inpW = mk(ad, 7, 0, O * c->I); b->inpb = mk(ad, 7, 1, c->I); b->emb = mk(ad, 7, 2, A * c->Ad);
    double *q[12]; for (int k = 0; k < 4; k++) for (int j = 0; j < 3; j++) q[j * 4 + k] = ad[j * 7 + 3 + k]; b->dec.init(q, c->Z, c->F, O); b->slowW = slow[0]; b->slowb = slow[1];
    b->ps = {&b->inpW, &b->inpb, &b->emb, &b->dec.W0, &b->dec.b0, &b->dec.W1, &b->dec.b1};
    b->model = &c->model; b->value = &c->value; b->on[0] = mk(hd, 4, 0, c->model.F * N); b->on[1] = mk(hd, 4, 1, N); b->sn[0] = mk(hd, 4, 2, (c->Z + c->G + c->Ad) * N); b->sn[1] = mk(hd, 4, 3, N); b->hp = {&b->on[0], &b->on[1], &b->sn[0], &b->sn[1]}; b->rel.assign(A, 0); b->has.assign(A, 0);
    b->act.init(ha, c->Z, c->Ad, c->F, O); b->blind.init(hb, c->Z, c->F, O); b->rules.push_back(new Rule); c->bodies.push_back(b); return (int)c->bodies.size() - 1;
}
API void pb_own(Core *c, int body, double **mo, double **va) { Body &b = *c->bodies[body]; b.model = new Fac; b.model->init(mo, c->Z, c->Ad, c->model.F, c->Z); b.value = new Net; b.value->init(va, c->Z, c->model.F, 1); }
API void pb_ways(Core *c, int even, int fresh) { c->even = even != 0; c->fresh = fresh != 0; }
API void pb_clear_window(Core *c) { c->win.clear(); }
API void pb_mix_copy(Core *from, Core *to) { to->gW = from->gW; to->gb = from->gb; if (to->gl) { to->gP[0].p = to->gW.data(); to->gP[1].p = to->gb.data(); } }   // the one who takes the exam gets the cells as they are now
API void pb_mix_read(Core *c, double *W, double *b, double *g) { std::copy(c->gW.begin(), c->gW.end(), W); std::copy(c->gb.begin(), c->gb.end(), b); if (g && c->gl) std::copy(c->gP[0].g.begin(), c->gP[0].g.end(), g); }   // only for checks
API void pb_since(Core *c, int64_t s) { c->since = s; }
API void pb_half(Core *c, int on) { c->half = on != 0; }
API void pb_lesson(Core *c, int see, int food) { c->see = see != 0; c->food = food != 0; c->guest = c->see; c->win.clear(); }
API void pb_guest(Core *c, int guest, int feel) { c->guest = guest != 0; c->see = feel == 0; }
API double pb_act(Core *c, int body, int train, int prev, const double *s, const double *d, const double *h, const double *hs, double *hn, double *hsn) {   // Encoder.step, code_slow
    Flush fz;
    Body &b = *c->bodies[body]; if (WAY) { where(*c, b, s, train != 0); if (WAY < 3) choose(*c, b); }
    if (HEAD && c->rule != c->had) {
        double *x = const_cast<double *>(h), *y = const_cast<double *>(hs); const bool old = HEAD == 2 && c->rule < (int)c->heads.size() && !c->heads[c->rule].empty();
        if (HEAD == 1) { std::fill(x, x + c->Z, 0.0); std::fill(y, y + c->Z, 0.0); } else if (old) { std::copy(c->heads[c->rule].begin(), c->heads[c->rule].end(), x); std::copy(c->slows[c->rule].begin(), c->slows[c->rule].end(), y); }
        const bool place = HEAD == 3 && c->at >= 0 && !c->places[c->at].head.empty(); if (place) { std::copy(c->places[c->at].head.begin(), c->places[c->at].head.end(), x); std::copy(c->places[c->at].slow.begin(), c->places[c->at].slow.end(), y); }
        if (HEAD == 1 || old || place) { c->win.clear(); c->times++; }
    }
    c->had = c->rule; double loss = -1; if (c->win.empty()) c->h0.assign(h, h + c->Z); peek(*c, b, s, prev, d, h, hn); c->win.push_back({Vec(s, s + b.S), Vec(d, d + b.N), prev, !c->see});
    if (train && (int)c->win.size() >= c->bptt) loss = learn_window(*c, b); if (!train) c->win.clear();
    code(*c, b, b.slowW, b.slowb, c->gs, s, prev, d, hs, hsn, nullptr);
    if (HEAD == 2 && (WAY == 3 || trust(*c, c->at, c->rule) >= 0.5)) { if ((int)c->heads.size() <= c->rule) { c->heads.resize(c->rule + 1); c->slows.resize(c->rule + 1); } c->heads[c->rule].assign(hn, hn + c->Z); c->slows[c->rule].assign(hsn, hsn + c->Z); if ((int)c->written.size() <= c->rule) c->written.resize(c->rule + 1, -1); c->written[c->rule] = c->seq; }
    if (HEAD == 3 && train && c->at >= 0) { Place &q = c->places[c->at]; if (q.head.empty()) { q.head.assign(c->Z, 0.0); q.slow.assign(c->Z, 0.0); } q.heads = std::min(q.heads + 1, 1000.0); for (int i = 0; i < c->Z; i++) { q.head[i] += (hn[i] - q.head[i]) / q.heads; q.slow[i] += (hsn[i] - q.slow[i]) / q.heads; } }
    return loss;
}
struct Node { double z[128], n[16], acc, score; int first, depth; };
API int pb_plan(Core *c, int body, const double *z, const double *needs, const double *bonus, double *best) {   // imagine.plan, all but the draw among equals
    Flush fz;
    Body &b = *c->bodies[body]; b.use(c->rule); Fac &m = *b.model; const int Z = c->Z, F = m.F, N = b.N, A = b.A, Ad = c->Ad, ZG = Z + c->G; int calls = 0; Vec pic, pv; Vec al(A * F), zl(F), sz(Z), sn(N), f(F); std::vector<Node> fr, ch;
    for (int a = 0; a < A; a++) lin(m.q[2], m.q[3], b.emb.p + a * Ad, Ad, F, &al[a * F]);
    auto expand = [&](const double *pz, const double *pn, int first, int depth, double acc, std::vector<Node> &to) -> bool {
        mixed(c->gW, c->gb, Z, c->G, c->gk, pz, pic); lin(m.q[0], m.q[1], pic.data(), ZG, F, zl.data()); vm(pic.data(), m.q[6].p, ZG, Z, sz.data()); vm(pic.data(), b.sn[0].p, ZG, N, sn.data());
        for (int a = 0; a < A; a++) { if (calls >= c->budget) return true; const double *e = b.emb.p + a * Ad; Node k; double t[128], u[16], dn[16], v; for (int i = 0; i < F; i++) f[i] = zl[i] * al[a * F + i];
            lin(m.q[4], m.q[5], f.data(), F, Z, k.z); std::copy(sz.begin(), sz.end(), t); addvm(e, m.q[6].p + ZG * Z, Ad, Z, t); add(t, m.q[7].p, Z); add(k.z, t, Z);
            lin(b.on[0], b.on[1], f.data(), F, N, dn); std::copy(sn.begin(), sn.end(), u); addvm(e, b.sn[0].p + ZG * N, Ad, N, u); add(u, b.sn[1].p, N); add(dn, u, N);
            for (int i = 0; i < N; i++) k.n[i] = std::min(std::max(pn[i] + dn[i], 0.0), 1.0);
            k.first = first < 0 ? a : first; k.depth = depth + 1; k.acc = acc + std::pow(c->gamma, depth) * (c->scale * (dot(pn, pn, N) - dot(k.n, k.n, N))); if (c->gv) { mixed(c->gW, c->gb, Z, c->G, c->gk, k.z, pv); b.value->fwd(pv.data(), &v); } else b.value->fwd(k.z, &v);
            k.score = k.acc + bonus[k.first] + std::pow(c->gamma, k.depth) * v; calls++; if (first < 0 || k.score > best[k.first]) best[k.first] = k.score; to.push_back(k); }
        return false; };
    auto top = [&](std::vector<Node> &v) { std::stable_sort(v.begin(), v.end(), [](const Node &x, const Node &y) { return x.score > y.score; }); if ((int)v.size() > c->topk) v.resize(c->topk); };
    expand(z, needs, -1, 0, 0.0, fr); top(fr);
    for (int d = 1; d < c->depth && calls < c->budget && !fr.empty(); d++) { ch.clear(); for (const Node &p : fr) if (expand(p.z, p.n, p.first, p.depth, p.acc, ch)) break; top(ch); fr.swap(ch); }
    return calls;
}
API void pb_learn1(Core *c, int body, int a, const double *z, const double *s2, const double *dneeds, double *zafter, double *errs) {   // peek, ActionModel.learn, ProgressHeads.learn
    Flush fz;
    Body &b = *c->bodies[body]; const int O = b.S + b.N; c->pb = body; c->z.assign(z, z + c->Z); peek(*c, b, s2, a, dneeds, z, zafter); c->za.assign(zafter, zafter + c->Z); b.use(c->rule); if (WAY && WAY != 3) judge(*c, b, z, a, dneeds); errs[0] = model_learn(*c, b, z, a, zafter, dneeds, !c->see);
    Vec t(O), y(O); std::copy(s2, s2 + b.S, t.begin()); std::copy(dneeds, dneeds + b.N, t.begin() + b.S);
    b.act.zero(); b.act.factors(z, b.emb.p + a * c->Ad); b.act.out(y.data()); for (int j = 0; j < O; j++) y[j] -= t[j]; errs[1] = dot(y.data(), y.data(), O) / O; for (double &u : y) u *= 2.0 / O; b.act.outback(y.data()); b.act.facback();
    b.blind.zero(); b.blind.fwd(z, y.data()); for (int j = 0; j < O; j++) y[j] -= t[j]; errs[2] = dot(y.data(), y.data(), O) / O; for (double &u : y) u *= 2.0 / O; b.blind.bwd(y.data(), nullptr);
    if (!c->see) { adam(b.act.ps, b.act.step, c->lr); adam(b.blind.ps, b.blind.step, c->lr); }
}
API void pb_learn2(Core *c, int a, int prev, int term, double r, double pri, const double *s, const double *d, const double *h, const double *n, const double *s2, const double *n2, int64_t *sizes) {   // Value.td_update, Replay.add
    Flush fz;
    Body &b = *c->bodies[c->pb]; if (!c->see) td(*c, b, c->z.data(), r, c->za.data(), term != 0); int e;
    if ((int)(c->nrec() + c->heap.size()) >= c->cap) { if (!c->heap.empty()) c->freel.push_back(c->pop()); else c->freel.push_back(c->recent[c->head++]); }
    if (c->freel.empty()) { e = (int)c->pool.size(); c->pool.emplace_back(); } else { e = c->freel.back(); c->freel.pop_back(); }
    Entry &x = c->pool[e]; x.s.assign(s, s + b.S); x.d.assign(d, d + b.N); x.h.assign(h, h + c->Z); x.needs.assign(n, n + b.N); x.s2.assign(s2, s2 + b.S); x.needs2.assign(n2, n2 + b.N); x.prev = prev; x.a = a; x.body = c->pb; x.term = term != 0; x.pri = pri; x.seq = c->seq++; x.own = !c->guest; x.feel = !c->see; x.rule = c->rule; c->relM.push_back(0); c->relV.push_back(0); c->where.push_back(e);
    c->recent.push_back(e); if (c->nrec() > 500) c->push(c->recent[c->head++]); if (c->head > 4096) { c->recent.erase(c->recent.begin(), c->recent.begin() + c->head); c->head = 0; }
    sizes[0] = (int64_t)c->nrec(); sizes[1] = (int64_t)(c->nrec() + c->heap.size());
}
API int64_t pb_memory(Core *c, int *m, int *v, uint8_t *kept) {                                              // read-only: per moment ever lived, how often it was relived, and whether he still has it
    if (m) { std::copy(c->relM.begin(), c->relM.end(), m); std::copy(c->relV.begin(), c->relV.end(), v); std::fill(kept, kept + c->seq, 0); for (size_t i = 0; i < c->nrec() + c->heap.size(); i++) kept[c->pool[c->whole(i)].seq] = 1; }
    return c->seq;
}
API void pb_learn3(Core *c, int n, const uint8_t *old, const double *u, const int64_t *rec, const int64_t *uni) {   // Replay.sample and sample_uniform (drawn in Python), their updates, update_slow
    Flush fz;
    const size_t W = c->nrec() + c->heap.size(); Vec cum; std::vector<int> pick(n); int io = 0, ir = 0; Vec zt(c->Z), z1(c->Z), dn(64);
    std::vector<int> may; size_t nr = 0; auto lives = [&](int i) { const Entry &e = c->pool[i]; return e.seq >= c->since && e.rule >= 0; }; if (c->since > 0 || c->dead > 0) { for (size_t k = 0; k < W; k++) if (lives(c->whole(k))) { may.push_back(c->whole(k)); if (k < c->nrec()) nr++; } }   // the moments he may relive; the recent ones come first
    for (int i = 0; i < n; i++) { if (!old[i]) { pick[i] = may.empty() ? c->recent[c->head + rec[ir++]] : may[rec[ir++] % nr]; continue; }
        if (c->even) { pick[i] = c->whole(std::min(W - 1, (size_t)(u[io++] * W))); continue; }
        if (cum.empty()) { cum.resize(W); double s = 0; for (size_t k = 0; k < W; k++) cum[k] = s += lives(c->whole(k)) ? c->pool[c->whole(k)].pri : 0.0; }
        pick[i] = c->whole(std::min(W - 1, (size_t)(std::upper_bound(cum.begin(), cum.end(), u[io++] * cum[W - 1]) - cum.begin()))); }
    auto enc = [&](const Entry &e) -> Body & { Body &b = *c->bodies[e.body]; peek(*c, b, e.s.data(), e.prev, e.d.data(), e.h.data(), zt.data());
        if (c->fresh && e.seq + 1 < (long long)c->where.size()) { Entry &n = c->pool[c->where[e.seq + 1]]; if (n.seq == e.seq + 1 && n.body == e.body) n.h = zt; } for (int j = 0; j < b.N; j++) dn[j] = e.needs2[j] - e.needs[j]; peek(*c, b, e.s2.data(), e.a, dn.data(), zt.data(), z1.data()); return b; };
    for (int i = 0; i < n; i++) { const Entry &e = c->pool[pick[i]]; TAUGHT[e.rule != c->rule]++; if (REST && e.rule != c->rule) continue; c->relM[e.seq]++; Body &b = enc(e); b.use(e.rule); model_learn(*c, b, zt.data(), e.a, z1.data(), dn.data(), e.feel != 0); }
    for (int i = 0; i < n; i++) { const Entry &e = c->pool[c->half && i % 2 == 0 ? c->recent[c->head + (size_t)uni[i] % c->nrec()] : may.empty() ? c->whole((size_t)uni[i]) : may[(size_t)uni[i] % may.size()]]; if (!e.feel || (REST && e.rule != c->rule)) continue; c->relV[e.seq]++; Body &B = enc(e); B.use(e.rule); const int N = B.N; td(*c, B, zt.data(), c->scale * (dot(e.needs.data(), e.needs.data(), N) - dot(e.needs2.data(), e.needs2.data(), N)), z1.data(), e.term); }
    Body &b = *c->bodies[c->pb]; b.use(c->rule); const double k = c->slow, q = 1.0 - k; for (int i = 0; i < b.inpW.n; i++) b.slowW[i] = q * b.slowW[i] + k * b.inpW.p[i]; for (int i = 0; i < b.inpb.n; i++) b.slowb[i] = q * b.slowb[i] + k * b.inpb.p[i];
    for (int g = 0; g < 9; g++) for (int i = 0; i < c->g[g].n; i++) c->gs[g][i] = q * c->gs[g][i] + k * c->gp[g][i];
}

API void pb_ways2(int way, double rate, double near, double strong, int enough, int fresh) { FRESH = fresh; WAY = way; RATE = rate; NEAR = near; STRONG = strong; ENOUGH = enough; }
API void pb_tell(Core *c, int r) { Body &b = *c->bodies[0]; b.use(c->rule); while ((int)b.rules.size() <= r) born(*c, b); c->rule = r; b.use(r); }   // way 3, from outside
API int64_t pb_notes(Core *c, int64_t *out) { int64_t *o = out; if (o) for (const Note &n : c->notes) { *o++ = n.seq; *o++ = n.what; *o++ = n.rule; *o++ = n.place; } return (int64_t)c->notes.size(); }
API int64_t pb_ratio(Core *c, double *o) { if (o) std::copy(c->ratio.begin(), c->ratio.end(), o); return (int64_t)c->ratio.size() / 4; }   // read only: moment, how wrong the rule in use was (1 = as wrong as expecting nothing), what his first need did
API void pb_now(Core *c, int64_t *o) { o[0] = c->rule; o[1] = c->at; o[2] = (int64_t)c->bodies[0]->rules.size(); o[3] = (int64_t)c->places.size(); o[4] = c->judged; }
API void pb_day(Core *from, Core *to) { if (EACH) to->places = from->places; to->look = from->look; to->at = from->at; to->rule = to->had = from->rule; to->heads = from->heads; to->slows = from->slows; }     // the one who takes the exam begins every room as he was that day
API void pb_rules_copy(Core *from, Core *to) {                                                                // ... and knows the rules and the places he knows (rule 0 lies in the Python arrays)
    Body &a = *from->bodies[0], &b = *to->bodies[0]; a.use(0); b.use(0); while (b.rules.size() < a.rules.size()) born(*to, b); for (size_t r = 1; r < a.rules.size(); r++) b.rules[r]->w = a.rules[r]->w;
    to->places = from->places; a.use(from->rule); pb_day(from, to); }
API void pb_glance(int on, int real) { GLANCE = on; REAL = real; }
API void pb_still(int on) { STILL = on; }
API void pb_record(int len, int back, int each) { LONG = len; BACK = back; EACH = each; }
API void pb_bar(double known, double unknown) { BAR = known; BAR0 = unknown; }
API void pb_settle(int on) { SETTLE = on; }
API int64_t pb_trusts(Core *c, double *o) { const int n = (int)c->bodies[0]->rules.size(); if (o) for (const Place &p : c->places) { *o++ = p.n; *o++ = (double)p.seen; for (int r = 0; r < n; r++) { int k = 0; if (r < (int)p.past.size()) for (char x : p.past[r]) k += x; *o++ = r < (int)p.past.size() ? (double)p.past[r].size() : 0.0; *o++ = k; } } return (int64_t)c->places.size() * (2 + 2 * n); }
API void pb_rest(int on) { REST = on; TAUGHT[0] = TAUGHT[1] = 0; }
API void pb_taught(int64_t *o) { o[0] = TAUGHT[0]; o[1] = TAUGHT[1]; }
API void pb_head(int how) { HEAD = how; }
API int64_t pb_written(Core *c, int r) { return r < (int)c->written.size() ? c->written[r] : -1; }
API int64_t pb_times(Core *c) { return c->times; }
static std::vector<P *> wires(Body &b, std::vector<long long *> &t) { Fac &m = *b.model; Net &v = *b.value; std::vector<P *> q(m.ps); q.insert(q.end(), v.ps.begin(), v.ps.end()); q.insert(q.end(), b.hp.begin(), b.hp.end()); t = {&m.step, &v.step, &b.hstep}; return q; }
API int64_t pb_rule_read(Core *c, int r, double *o) { Body &b = *c->bodies[0]; const int was = b.cur; b.use(r); std::vector<long long *> t; int64_t n = 3; for (P *p : wires(b, t)) { n += 3 * (int64_t)p->n; if (o) for (const double *x : {p->p, p->m, p->v}) { std::copy(x, x + p->n, o); o += p->n; } } if (o) for (long long *k : t) *o++ = (double)*k; b.use(was); return n; }
API void pb_rule_write(Core *c, int r, const double *in) { Body &b = *c->bodies[0]; const int was = b.cur; b.use(r); std::vector<long long *> t; for (P *p : wires(b, t)) for (double *x : {p->p, p->m, p->v}) { std::copy(in, in + p->n, x); in += p->n; } for (long long *k : t) *k = (long long)*in++; b.use(was); }
