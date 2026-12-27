"""Makes core.cpp of this study out of portable/fast/core.cpp, one marked change after the other, and builds the engine. Bob himself is not changed.
New, all switched off unless asked for (pb_front, pb_dream):
  front 0  nothing: the main Bob
  front 1  his senses are taken apart on the way in (m, T: worked out in brain.py from what he feels); what he guesses and what he stores are the plain senses
  front 2  the plain way in stays; beside it wires from the taken-apart senses, which start at 0
  dream n  when his senses part learns (every 16 steps), it also relives: n stretches of his stored moments, each up to `run` steps long as far as the moments that follow are still there; they count together as much as the 16 new steps
  weight   how much the relived stretches count against the new steps (1 = as much)
  calm t   his senses part learns with step 1 / (1 + steps lived / t), never under a twentieth; 0 = always the same step
  sl       the step of his senses part, times this
  every k  besides, his senses part relives (and learns only from that) every k steps
  python build_core.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable.fast import build  # noqa: E402

LIB = HERE.parents[1] / "output" / "quiet_wires_engine" / ("v3_" + build.LIB.name)
S = (HERE.parents[1] / "fast" / "core.cpp").read_text(encoding="utf-8")


def put(old, new, n=1):
    global S
    assert S.count(old) == n, (S.count(old), old)
    S = S.replace(old, new)


put("struct Tape { Vec x, h, r, z, n; };", "struct Tape { Vec x, h, r, z, n, in, u; };")
put("    Fac *model = nullptr; Net *value = nullptr; Fac act; Net blind;", "    int front = 0; const double *fm = nullptr, *fT = nullptr; P xW; double *slowX = nullptr;                    // the way in: 0 plain, 1 taken apart, 2 both\n    Fac *model = nullptr; Net *value = nullptr; Fac act; Net blind;")
put("    Vec z, za; int pb = 0; ", "    int dream = 0, run = 1; double dw = 1, calm = 0, sl = 1; int every = 0; long long tick = 0; uint64_t dice = 1; int dreamt = 0;                                                  // the senses part relives too\n    Vec z, za; int pb = 0; ")
put("static void code(const Core &c, const Body &b, const double *W, const double *bb, double *const *w, const double *s, int prev, const double *d, const double *h, double *out, Tape *tp) {   // Encoder.peek / code_slow\n"
    "    double in[512], x[256]; std::copy(s, s + b.S, in); std::copy(d, d + b.N, in + b.S); vm(in, W, b.S + b.N, c.I, x); add(x, bb, c.I);",
    "static void apart(const Body &b, const double *s, double *u) {                                                // T (s - m), never louder than 4\n"
    "    for (int j = 0; j < b.S; j++) { double y = 0; const double *t = b.fT + (size_t)j * b.S; for (int i = 0; i < b.S; i++) y += t[i] * (s[i] - b.fm[i]); u[j] = std::min(4.0, std::max(-4.0, y)); }\n}\n"
    "static void code(const Core &c, const Body &b, const double *W, const double *bb, const double *X, double *const *w, const double *s, int prev, const double *d, const double *h, double *out, Tape *tp) {   // Encoder.peek / code_slow\n"
    "    double in[512], x[256], u[512]; std::copy(s, s + b.S, in); std::copy(d, d + b.N, in + b.S); if (b.front) apart(b, s, u); if (b.front == 1) std::copy(u, u + b.S, in); vm(in, W, b.S + b.N, c.I, x); add(x, bb, c.I);\n"
    "    if (b.front == 2) addvm(u, X, b.S, c.I, x); if (tp) { tp->in.assign(in, in + b.S + b.N); if (b.front == 2) tp->u.assign(u, u + b.S); }")
put("code(c, b, b.inpW.p, b.inpb.p, c.gp, s, prev, d, h, out, tp); }", "code(c, b, b.inpW.p, b.inpb.p, b.xW.p, c.gp, s, prev, d, h, out, tp); }")
put("code(*c, b, b.slowW, b.slowb, c->gs, s, prev, d, hs, hsn, nullptr);", "code(*c, b, b.slowW, b.slowb, b.slowX, c->gs, s, prev, d, hs, hsn, nullptr);")
# the learning of the senses part, taken out of learn_window so that a relived stretch can use it too
put("static double learn_window(Core &c, Body &b) {                                                                // Encoder._window_grads, _learn_window\n"
    "    const int n = (int)c.win.size(), Z = c.Z, O = b.S + b.N, X = c.I + c.Ad; std::vector<Tape> tp(n); std::vector<Vec> hs(n, Vec(Z)), dh(n, Vec(Z, 0.0)); Vec h = c.h0, pred(O), d(O), in(O); double loss = 0;\n"
    "    for (P *p : c.gps) p->zero(); for (P *p : b.ps) p->zero();\n"
    "    for (int i = 0; i < n; i++) { peek(c, b, c.win[i].s.data(), c.win[i].a, c.win[i].d.data(), h.data(), hs[i].data(), &tp[i]); h = hs[i]; }",
    "static double window_grads(Core &c, Body &b, const std::vector<Win> &win, const Vec &h0, double part) {       // Encoder._window_grads; adds `part` of the gradients to what is there\n"
    "    const int n = (int)win.size(), Z = c.Z, O = b.S + b.N, X = c.I + c.Ad; std::vector<Tape> tp(n); std::vector<Vec> hs(n, Vec(Z)), dh(n, Vec(Z, 0.0)); Vec h = h0, pred(O), d(O); double loss = 0;\n"
    "    for (int i = 0; i < n; i++) { peek(c, b, win[i].s.data(), win[i].a, win[i].d.data(), h.data(), hs[i].data(), &tp[i]); h = hs[i]; }")
put("for (int j = 0; j < O; j++) d[j] = pred[j] - (j < b.S ? c.win[i + 1].s[j] : c.win[i + 1].d[j - b.S]);", "for (int j = 0; j < O; j++) d[j] = pred[j] - (j < b.S ? win[i + 1].s[j] : win[i + 1].d[j - b.S]);")
put("const double k = 2.0 / ((double)O * (n - 1)); for (double &u : d) u *= k;", "const double k = part * 2.0 / ((double)O * (n - 1)); for (double &u : d) u *= k;")
put("        std::copy(c.win[i].s.begin(), c.win[i].s.end(), in.begin()); std::copy(c.win[i].d.begin(), c.win[i].d.end(), in.begin() + b.S); back(b.inpW, b.inpb, in.data(), dx.data(), O, c.I);\n"
    "        if (c.win[i].a >= 0) for (int j = 0; j < c.Ad; j++) b.emb.g[c.win[i].a * c.Ad + j] += dx[c.I + j]; }\n"
    "    adam(c.gps, c.gstep, c.lr); adam(b.ps, b.step, c.lr); c.win.clear(); return n > 1 ? loss / (n - 1) : 0.0;\n}",
    "        back(b.inpW, b.inpb, e.in.data(), dx.data(), O, c.I);\n"
    "        if (b.front == 2) for (int q = 0; q < b.S; q++) { const double uq = e.u[q]; for (int j = 0; j < c.I; j++) b.xW.g[q * c.I + j] += uq * dx[j]; }\n"
    "        if (win[i].a >= 0) for (int j = 0; j < c.Ad; j++) b.emb.g[win[i].a * c.Ad + j] += dx[c.I + j]; }\n"
    "    return n > 1 ? loss / (n - 1) : 0.0;\n}\n"
    "static double dreams(Core &c, std::vector<char> &met) {                                                       // stretches of stored moments, evenly picked, each through the way in of the body it was lived in\n"
    "    const size_t W = c.nrec() + c.heap.size(); struct Old { std::vector<Win> w; Vec h; int body; }; std::vector<Old> all; int steps = 0;\n"
    "    for (int k = 0; k < c.dream && W; k++) { c.dice = c.dice * 6364136223846793005ull + 1442695040888963407ull; const Entry *e = &c.pool[c.whole((size_t)((double)(c.dice >> 11) * 0x1p-53 * W))];\n"
    "        const int body = e->body; const Body &b = *c.bodies[body]; std::vector<Win> w; const Vec h0 = e->h; w.push_back({e->s, e->d, e->prev});\n"
    "        for (int j = 0; j < c.run; j++) { Vec d2(b.N); for (int q = 0; q < b.N; q++) d2[q] = e->needs2[q] - e->needs[q]; w.push_back({e->s2, d2, e->a}); steps++;\n"
    "            const long long nx = e->seq + 1; if (nx >= (long long)c.where.size()) break; const Entry &f = c.pool[c.where[nx]]; if (f.seq != nx || f.body != body || f.prev < 0 || f.s != e->s2) break; e = &f; }\n"
    "        all.push_back({w, h0, body}); met[body] = 1; }\n"
    "    double loss = 0; for (auto &x : all) loss += window_grads(c, *c.bodies[x.body], x.w, x.h, c.dw * (double)(x.w.size() - 1) / steps); c.dreamt += steps; return loss;\n}\n"
    "static double learn_window(Core &c, Body &b, int body) {                                                      // Encoder._learn_window\n"
    "    for (P *p : c.gps) p->zero(); for (Body *q : c.bodies) for (P *p : q->ps) p->zero(); std::vector<char> met(c.bodies.size(), 0); met[body] = 1;\n"
    "    const double loss = window_grads(c, b, c.win, c.h0, 1.0); if (c.dream) dreams(c, met);\n"
    "    const double f = c.sl * (c.calm > 0 ? std::max(0.05, 1 / (1 + c.gstep * 16 / c.calm)) : 1.0); adam(c.gps, c.gstep, f * c.lr); for (size_t q = 0; q < c.bodies.size(); q++) if (met[q]) adam(c.bodies[q]->ps, c.bodies[q]->step, f * c.lr); c.win.clear(); return loss;\n}")
put("loss = learn_window(*c, b);", "loss = learn_window(*c, b, body);")
put("for (int i = 0; i < b.inpb.n; i++) b.slowb[i] = q * b.slowb[i] + k * b.inpb.p[i];", "for (int i = 0; i < b.inpb.n; i++) b.slowb[i] = q * b.slowb[i] + k * b.inpb.p[i]; if (b.front == 2) for (int i = 0; i < b.xW.n; i++) b.slowX[i] = q * b.slowX[i] + k * b.xW.p[i];")
put("    Body &b = *c->bodies[c->pb]; const double k = c->slow, q = 1.0 - k;",
    "    if (c->every && ++c->tick % c->every == 0) { for (P *p : c->gps) p->zero(); for (Body *q : c->bodies) for (P *p : q->ps) p->zero(); std::vector<char> met(c->bodies.size(), 0); dreams(*c, met);\n"
    "        adam(c->gps, c->gstep, c->sl * c->lr); for (size_t q = 0; q < c->bodies.size(); q++) if (met[q]) adam(c->bodies[q]->ps, c->bodies[q]->step, c->sl * c->lr); }\n"
    "    Body &b = *c->bodies[c->pb]; const double k = c->slow, q = 1.0 - k;")
put("API void pb_clear_window(Core *c)", "API void pb_front(Core *c, int body, int kind, const double *m, const double *T, double **x, double *slow) { Body &b = *c->bodies[body]; b.front = kind; b.fm = m; b.fT = T; if (kind == 2) { b.xW = mk(x, 1, 0, b.S * c->I); b.slowX = slow; b.ps.push_back(&b.xW); } }\n"
    "API void pb_dream(Core *c, int n, int run, int seed) { c->dream = n; c->run = run; c->dice = 0x9E3779B97F4A7C15ull * (uint64_t)(seed + 1); }\n"
    "API int pb_dreamt(Core *c) { return c->dreamt; }\n"
    "API void pb_grown(Core *c, double dw, double calm, double sl, int every) { c->dw = dw; c->calm = calm; c->sl = sl; c->every = every; }\n"
    "API void pb_clear_window(Core *c)")

if __name__ == "__main__":
    (HERE / "core.cpp").write_text(S, encoding="utf-8")
    LIB.parent.mkdir(parents=True, exist_ok=True)
    build.HERE = HERE
    print("built", build.build(LIB))
