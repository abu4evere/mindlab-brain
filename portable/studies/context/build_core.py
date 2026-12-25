"""Makes core.cpp of this folder: the engine of studies/wrong_rule plus two things, both without effect until they are used.
  pb_rule(K, soften, apply, mem, line)   every wire carries two numbers of its own. `side`: how one-sided the last pushes on it were (about `mem` full steps of learning; 0 = they cancel each other, 1 = all the same way).
                     `hard`: grows with every push while the pushes cancel each other (he uses the wire and it sits right). When side is above `line`, experience keeps contradicting the wire:
                     soften = 1: it gets soft again (hard shrinks by |push| / mem);  soften = 0: it only stops growing so fast.  Its change is divided by 1 + hard / K when apply = 1.  K = 0: off, as before.
  pb_spare(n, amp, radius, big)          the last n of his mixing cells are spare: silent from birth. When something he feels goes against what he expected, by `big` times more than usual, and the wires that spoke are hard (half their speed or less),
                     and no spare cell speaks for this picture yet, one spare cell takes this picture as its own: from now on it speaks only in pictures that look like it. Its wires start at 0 and soft.
  pb_seen(...)       read only: hard and side of every wire, part by part;  pb_adam(...) the learning rule alone, for the check by hand
Also: cells that are silent are skipped in the sums (adding 0 changes nothing), only to be faster.
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "wrong_rule" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)


put("// MADE BY build_core.py (studies/wrong_rule)", "// MADE BY build_core.py (studies/context): the engine below plus pb_rule and pb_spare. Do not edit by hand.\n//\n// MADE BY build_core.py (studies/wrong_rule)")
put("struct P { double *p, *m, *v; int n; Vec g;", "static double KH = 0, MEM = 100, LINE = 0.5; static int SOFTEN = 0, APPLY = 1;\nstruct P { double *p, *m, *v; int n; Vec g, hard, side; void own() { if ((int)hard.size() != n) { hard.assign(n, 0.0); side.assign(n, 0.0); } }")
put("""        double *R p = q->p, *R m = q->m, *R v = q->v; const double *R g = q->g.data(); const int n = q->n;
""", """        double *R p = q->p, *R m = q->m, *R v = q->v; const double *R g = q->g.data(); const int n = q->n;
        if (KH > 0) {
            q->own(); double *R u = q->hard.data(), *R s = q->side.data(); const double rate = 1.0 / MEM, on = APPLY ? 1.0 / KH : 0.0, sf = SOFTEN ? 1.0 : 0.0;
#pragma omp simd
            for (int i = 0; i < n; i++) {
                m[i] = m[i] * b1 + c1 * g[i]; v[i] = v[i] * b2 + c2 * (g[i] * g[i]);
                const double d = (m[i] / B1) / (std::sqrt(v[i] / B2) + eps), a = std::fabs(d); s[i] += rate * (d - a * s[i]); const double r = std::fabs(s[i]);
                p[i] -= lr * d / (1.0 + on * u[i]);
                const double against = r > LINE ? sf : 0.0; u[i] += (1.0 - against) * a * (1.0 - r) - against * u[i] * a * rate;
            }
            continue;
        }
""")
put("    for (int i = 0; i < ni; i++) { const double xi = x[i], *R w = W + (size_t)i * no;", "    for (int i = 0; i < ni; i++) { const double xi = x[i], *R w = W + (size_t)i * no; if (xi == 0) continue;")
put("    for (int i = 0; i < ni; i++) { const double xi = x[i]; double *R g = W.g.data() + (size_t)i * no;", "    for (int i = 0; i < ni; i++) { const double xi = x[i]; double *R g = W.g.data() + (size_t)i * no; if (xi == 0) continue;")
i, j = s.index("static void mixed("), s.index("static void gru(")
s = s[:i] + """static int SPARE = 0; static double AMP = 1, RAD2 = 1, BIG = 4;
static void mixed(const Vec &W, const Vec &b, int Z, int G, int k, const double *z, Vec &out) {   // his picture, and behind it what the mixing cells make of it; the last SPARE cells speak only near their own picture
    out.resize(Z + G); std::copy(z, z + Z, out.begin()); if (!G) return; double *g = out.data() + Z; const int G0 = G - SPARE; vm(z, W.data(), Z, G, g); add(g, b.data(), G);
    if (!k) { for (int i = 0; i < G; i++) g[i] = std::tanh(g[i]); return; }
    Vec s(g, g + G0); std::nth_element(s.begin(), s.begin() + (G0 - k), s.end()); const double cut = s[G0 - k]; for (int i = 0; i < G0; i++) g[i] = std::max(g[i] - cut, 0.0);
    for (int j = G0; j < G; j++) { if (b[j] == 0) { g[j] = 0; continue; } double d = 0; for (int i = 0; i < Z; i++) { const double e = z[i] - W[(size_t)i * G + j]; d += e * e; } g[j] = AMP * std::max(0.0, 1.0 - d / RAD2); } }
""" + s[j:]
put("Vec z, za; int pb = 0;", "double usual = -1; long long took = 0; std::vector<long long> when; Vec z, za; int pb = 0;")
put("static void td(Core &c, Body &b,", """static void recruit(Core &c, Body &b, const double *z, int a, const double *dt) {
    Fac &m = *b.model; const int Z = c.Z, N = b.N, F = m.F, G = c.G, S = Z + G + c.Ad; double dn[64], s[64]; Vec x; mixed(c.gW, c.gb, Z, G, c.gk, z, x);
    m.factors(x.data(), b.emb.p + a * c.Ad); lin(b.on[0], b.on[1], m.f.data(), F, N, dn); lin(b.sn[0], b.sn[1], m.za.data(), S, N, s); double e = 0; for (int j = 0; j < N; j++) { const double k = dn[j] + s[j] - dt[j]; e += k * k; } e = std::sqrt(e);
    const double was = c.usual; c.usual = was < 0 ? e : was + 0.001 * (e - was); if (was < 0 || e <= BIG * was || c.took >= SPARE) return;
    for (int j = G - SPARE; j < G; j++) if (x[Z + j] > 0.5 * AMP) return;                                       // a spare cell knows this picture already
    P &A = m.q[0], &B = b.sn[0]; A.own(); B.own(); double all = 0, slow = 0; const double on = 1.0 / KH;
    for (int i = 0; i < Z + G; i++) { if (x[i] == 0) continue; for (int j = 0; j < F; j++) { const double w = std::fabs(x[i] * A.p[i * F + j]); all += w; slow += w / (1.0 + on * A.hard[i * F + j]); }
        for (int j = 0; j < N; j++) { const double w = std::fabs(x[i] * B.p[i * N + j]); all += w; slow += w / (1.0 + on * B.hard[i * N + j]); } }
    if (slow > 0.5 * all) return;                                                                              // his wires here are still soft: he just learns
    const int j = G - SPARE + (int)c.took++; c.when.push_back(c.seq); c.gb[j] = 1; for (int i = 0; i < Z; i++) c.gW[(size_t)i * G + j] = z[i];
    auto clean = [&](P &q, int row, int no) { q.own(); for (int k = row * no; k < (row + 1) * no; k++) q.p[k] = q.m[k] = q.v[k] = q.hard[k] = q.side[k] = 0; }; clean(m.q[0], Z + j, F); clean(m.q[6], Z + j, Z); clean(b.sn[0], Z + j, N);
}
static void td(Core &c, Body &b,""")
put("c->za.assign(zafter, zafter + c->Z); errs[0] =", "c->za.assign(zafter, zafter + c->Z); if (SPARE && KH > 0) recruit(*c, b, z, a, dneeds); errs[0] =")
put("API void pb_since(Core *c, int64_t s) { c->since = s; }", """API void pb_since(Core *c, int64_t s) { c->since = s; }
API void pb_rule(double k, int soften, int apply, double mem, double line) { KH = k; SOFTEN = soften; APPLY = apply; MEM = mem; LINE = line; }
API void pb_spare(int n, double amp, double radius, double big) { SPARE = n; AMP = amp; RAD2 = radius * radius; BIG = big; }
API int64_t pb_took(Core *c, int64_t *when) { std::copy(c->when.begin(), c->when.end(), when); return c->took; }
API int64_t pb_seen(Core *c, int part, int64_t max, double *hard, double *side) {   // 0 senses part, 1 predictor, 2 need head, 3 scorer; first body
    Body &b = *c->bodies[0]; int64_t n = 0; for (P *p : part == 0 ? c->gps : part == 1 ? b.model->ps : part == 2 ? b.hp : b.value->ps) for (size_t i = 0; i < p->hard.size(); i++) if (n < max) { hard[n] = p->hard[i]; side[n++] = p->side[i]; } return n; }
API void pb_adam(int n, int steps, double lr, const double *g, double *p, double *m, double *v, double *hard, double *side) {
    P q; q.p = p; q.m = m; q.v = v; q.n = n; q.g.assign(n, 0.0); std::vector<P *> ps = {&q}; long long t = 0;
    for (int k = 0; k < steps; k++) { std::copy(g + (size_t)k * n, g + (size_t)(k + 1) * n, q.g.begin()); adam(ps, t, lr); } std::copy(q.hard.begin(), q.hard.end(), hard); std::copy(q.side.begin(), q.side.end(), side); }""")
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import context
    print("built", context.make())
