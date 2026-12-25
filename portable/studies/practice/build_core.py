"""Makes core.cpp of this folder: the engine of studies/wrong_rule plus one thing, without effect until it is used.
  pb_hard(K, even)   a wire gets harder to change the more it was practised. Practice of a wire = how much learning has pushed it so far, summed over his life
                     (in full steps of the learning rule, with or without success). Its next change is divided by 1 + practice / K. K = 0: off, as before.
                     even = 1: in every array of wires all changes are divided by one common number, such that the array moves just as much in this step (only the spreading is lost).
  pb_use(...)        read only: the practice of every wire, part by part
  pb_adam(...)       the learning rule alone, for the check by hand
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "wrong_rule" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)


put("// MADE BY build_core.py (studies/wrong_rule)", "// MADE BY build_core.py (studies/practice): the engine below plus pb_hard. Do not edit by hand.\n//\n// MADE BY build_core.py (studies/wrong_rule)")
put("struct P { double *p, *m, *v; int n; Vec g;", "static double HARD = 0; static int EVEN = 0;\nstruct P { double *p, *m, *v; int n; Vec g, use, f;")
put("""        double *R p = q->p, *R m = q->m, *R v = q->v; const double *R g = q->g.data(); const int n = q->n;
""", """        double *R p = q->p, *R m = q->m, *R v = q->v; const double *R g = q->g.data(); const int n = q->n;
        if (HARD > 0) {
            if ((int)q->use.size() != n) { q->use.assign(n, 0.0); q->f.assign(n, 1.0); }
            double *R u = q->use.data(), *R f = q->f.data(); double moved = 0, all = 0;
#pragma omp simd reduction(+ : moved, all)
            for (int i = 0; i < n; i++) {
                m[i] = m[i] * b1 + c1 * g[i]; v[i] = v[i] * b2 + c2 * (g[i] * g[i]);
                const double d = std::fabs((m[i] / B1) / (std::sqrt(v[i] / B2) + eps)); f[i] = 1.0 / (1.0 + u[i] / HARD); moved += d * f[i]; all += d; u[i] += d;
            }
            const double one = all > 0 ? moved / all : 1.0;
            const double share = EVEN ? one : 0, own = EVEN ? 0 : 1;
#pragma omp simd
            for (int i = 0; i < n; i++) p[i] -= lr * (share + own * f[i]) * (m[i] / B1) / (std::sqrt(v[i] / B2) + eps);
            continue;
        }
""")
put("API void pb_since(Core *c, int64_t s) { c->since = s; }", """API void pb_since(Core *c, int64_t s) { c->since = s; }
API void pb_hard(double k, int even) { HARD = k; EVEN = even; }
API int64_t pb_use(Core *c, int part, int64_t max, double *out) {   // 0 senses part, 1 predictor, 2 need head, 3 scorer; first body
    Body &b = *c->bodies[0]; int64_t n = 0; for (P *p : part == 0 ? c->gps : part == 1 ? b.model->ps : part == 2 ? b.hp : b.value->ps) for (double u : p->use) if (n < max) out[n++] = u; return n; }
API void pb_adam(int n, int steps, double lr, const double *g, double *p, double *m, double *v, double *use) {
    P q; q.p = p; q.m = m; q.v = v; q.n = n; q.g.assign(n, 0.0); std::vector<P *> ps = {&q}; long long t = 0;
    for (int k = 0; k < steps; k++) { std::copy(g + (size_t)k * n, g + (size_t)(k + 1) * n, q.g.begin()); adam(ps, t, lr); } std::copy(q.use.begin(), q.use.end(), use); }""")
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import practice
    print("built", practice.make())
