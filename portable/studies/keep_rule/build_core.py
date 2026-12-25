"""Makes core.cpp of this folder: the engine of studies/wrong_rule plus rules he can keep, trust less, revise or set aside. Without effect until it is used (way 0).
A rule is everything behind his picture of the moment: what he expects to come next, what he expects to feel, and what it is worth (predictor, need head, scorer). The senses part is one for all rules.
  pb_ways2(way, rate, near, strong, enough, fresh)    way 0 off; 1 he never revises, he always sets a separate rule beside the old one; 2 he revises the rule if it had worked under these conditions before, else a separate one;
                                       3 he is told (from outside) which rule holds; 4 he only counts, and never acts on it (for the check)
  places     he averages what he sees (`rate` per step) and calls it the place he knows if it is within `near` of it, else a new one. Nobody tells him where he is
  a judged moment    his need moved more than `strong` times as much as it usually does (a bite). Every rule he has says what it had expected. "Right" = his need went the way the rule expected
  doubt      of the rule in use: +1 when it was wrong, -1 when it was right, never below 0 or above `enough`. One wrong moment is evidence, not proof; at `enough` it fails repeatedly. In a place where this rule has never held he trusts it less from the start: `fresh` is enough there
  trust      for every place and every rule: the last 5 judged moments there (known from 4 on). He goes on with the rule he uses, unless it was right in less than half of them here (or is not known here) and another was right in 4 of 5
  a rule that once held (right in 4 of 5 somewhere) and now fails repeatedly: if another rule was right in 3 of the last 4, he takes that one. If none fits, way 1 makes a copy that goes on learning, and the old one is kept as it is;
             way 2 does the same if the old rule had never held in this place; if it had, the rule itself goes on learning, and its old days are not relived any more.
             Where the old rule had held and fails now, his trust in it is gone in every place until it is right again
  every remembered moment belongs to the rule he used then, and when it is relived it teaches that rule only. The moments since the old rule last worked go to the new one
Also: cells that are silent are skipped in the sums (adding 0 changes nothing), only to be faster.
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "wrong_rule" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)


put("// MADE BY build_core.py (studies/wrong_rule)", "// MADE BY build_core.py (studies/keep_rule): the engine below plus rules he can keep, trust less, revise or set aside. Do not edit by hand.\n//\n// MADE BY build_core.py (studies/wrong_rule)")
put("    for (int i = 0; i < ni; i++) { const double xi = x[i], *R w = W + (size_t)i * no;", "    for (int i = 0; i < ni; i++) { const double xi = x[i], *R w = W + (size_t)i * no; if (xi == 0) continue;")
put("    for (int i = 0; i < ni; i++) { const double xi = x[i]; double *R g = W.g.data() + (size_t)i * no;", "    for (int i = 0; i < ni; i++) { const double xi = x[i]; double *R g = W.g.data() + (size_t)i * no; if (xi == 0) continue;")
put("long long seq; char own = 1, feel = 1; };", "long long seq; char own = 1, feel = 1; int rule = 0; };")
put("struct Body {\n", """struct Rule { Fac *model = nullptr; Net *value = nullptr; P on[2], sn[2]; long long hstep = 0; Fac M; Net V; Vec w; bool held = false; };   // a rule that is set aside; the one in use lies in Body itself
struct Body {
    std::vector<Rule *> rules; int cur = 0;
    void swap(Rule &q) { std::swap(model, q.model); std::swap(value, q.value); for (int i = 0; i < 2; i++) { std::swap(on[i], q.on[i]); std::swap(sn[i], q.sn[i]); } std::swap(hstep, q.hstep); }
    void use(int r) { if (r == cur) return; swap(*rules[cur]); swap(*rules[r]); cur = r; }
""")
put("struct Core {\n", """struct Place { Vec mu; double n = 0; std::vector<std::vector<char>> past; std::vector<char> worked; };                     // past: rule by rule, the last 5 judged moments here
struct Judged { int place; std::vector<char> ok; };
struct Note { long long seq; int what, rule, place; };                                                        // 1 another rule fits again, 2 revised, 3 a separate rule, 4 another rule by the look of the place, 5 a rule fails in vain but there is no room for more
struct Core {
    std::vector<Place> places; Vec look; int at = -1, rule = 0; double moved = -1; std::vector<Judged> last; int doubt = 0; long long good = 0, dead = 0, judged = 0; std::vector<Note> notes; Vec ratio;
""")
put("static double model_learn(Core &c, Body &b,", """static int WAY = 0, MOST = 8; static int ENOUGH = 4, FRESH = 4; static double RATE = 0.2, NEAR = 1.2, STRONG = 3;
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
    if (best > NEAR * NEAR) { p = -1; if (learning && c.places.size() < 50) { Place q; q.mu = c.look; c.places.push_back(q); p = (int)c.places.size() - 1; } }
    if (p >= 0 && learning) { Place &q = c.places[p]; q.n = std::min(q.n + 1, 1000.0); for (int i = 0; i < b.S; i++) q.mu[i] += (c.look[i] - q.mu[i]) / q.n; }
    c.at = p;
}
static double trust(const Core &c, int place, int r) { if (place < 0) return -1; const Place &p = c.places[place]; if (r >= (int)p.past.size() || p.past[r].size() < 4) return -1; double k = 0; for (char x : p.past[r]) k += x; return k / p.past[r].size(); }   // -1 = not known here
static void lose(Core &c, int r) { for (Place &q : c.places) if (r < (int)q.past.size()) q.past[r].clear(); }   // his trust in it is gone everywhere, until it is right again
static void choose(Core &c, Body &b) {
    const double mine = trust(c, c.at, c.rule); if (mine >= 0.5) return; double best = 0.79; int r = -1; for (int k = 0; k < (int)b.rules.size(); k++) { const double t = trust(c, c.at, k); if (t > best) { best = t; r = k; } }
    if (r >= 0 && r != c.rule) { if (mine >= 0 && c.places[c.at].worked[c.rule]) lose(c, c.rule); c.rule = r; c.doubt = 0; c.good = c.seq; c.notes.push_back({c.seq, 4, r, c.at}); }
}
static void give(Core &c, int from, int to, long long since) { for (long long q = since; q < c.seq; q++) { Entry &e = c.pool[c.where[q]]; if (e.seq == q && e.rule == from) e.rule = to; } }
static void judge(Core &c, Body &b, const double *z, int a, const double *dt) {
    const int Z = c.Z, N = b.N, S = Z + c.G + c.Ad; double nd = std::sqrt(dot(dt, dt, N)); const double was = c.moved; c.moved = was < 0 ? nd : was + 0.001 * (nd - was); if (was < 0 || nd <= STRONG * was || c.at < 0) return;
    Vec x; mixed(c.gW, c.gb, Z, c.G, c.gk, z, x); Place &p = c.places[c.at]; const int n = (int)b.rules.size(); p.past.resize(std::max((int)p.past.size(), n)); p.worked.resize(std::max((int)p.worked.size(), n), 0); Judged j; j.place = c.at; c.judged++;
    for (int r = 0; r < n; r++) { b.use(r); Fac &m = *b.model; double dn[64], s[64]; m.factors(x.data(), b.emb.p + a * c.Ad); lin(b.on[0], b.on[1], m.f.data(), m.F, N, dn); lin(b.sn[0], b.sn[1], m.za.data(), S, N, s);
        double e = 0, way = 0; for (int i = 0; i < N; i++) { const double y = dn[i] + s[i], k = y - dt[i]; e += k * k; way += y * dt[i]; } const char ok = way > 0; if (r == c.rule) { c.ratio.push_back((double)c.seq); c.ratio.push_back(std::sqrt(e) / nd); c.ratio.push_back(dt[0]); c.ratio.push_back(way / (nd * nd)); } j.ok.push_back(ok); std::vector<char> &h = p.past[r]; h.push_back(ok); if (h.size() > 5) h.erase(h.begin());
        int k = 0; for (char y : h) k += y; if (k >= 4) { p.worked[r] = 1; b.rules[r]->held = true; } }
    b.use(c.rule); c.last.push_back(j); if (c.last.size() > 4) c.last.erase(c.last.begin()); c.doubt = j.ok[c.rule] ? std::max(0, c.doubt - 1) : std::min(ENOUGH, c.doubt + 1); if (!c.doubt) { c.good = c.seq + 1; return; }
    if (WAY > 2 || c.doubt < std::min(ENOUGH, FRESH) || !b.rules[c.rule]->held) return;
    int best = 2, r = -1; for (int k = 0; k < n; k++) { int y = 0; for (const Judged &q : c.last) y += k < (int)q.ok.size() && q.ok[k]; if (k != c.rule && y > best) { best = y; r = k; } }
    const int old = c.rule; int pl = c.at, most = 0; for (const Judged &q : c.last) { int y = 0; for (const Judged &o : c.last) y += o.place == q.place; if (y >= most) { most = y; pl = q.place; } }   // the place of most of the last four
    const bool here = old < (int)c.places[pl].worked.size() && c.places[pl].worked[old];
    if (c.doubt < (here ? ENOUGH : FRESH)) return;
    if (r >= 0) { give(c, old, r, c.good); c.rule = r; if (here) lose(c, old); c.notes.push_back({c.seq, 1, r, pl}); }
    else if (WAY == 2 && here) {
        for (size_t i = 0; i < c.nrec() + c.heap.size(); i++) { Entry &e = c.pool[c.whole(i)]; if (e.rule == old && e.seq < c.good) { e.rule = -1; c.dead++; } }
        lose(c, old); for (Place &q : c.places) if (old < (int)q.worked.size()) q.worked[old] = 0; b.rules[old]->held = false; c.notes.push_back({c.seq, 2, old, pl}); }
    else if (n < MOST) { r = born(c, b); if (here) lose(c, old); give(c, old, r, c.good); c.rule = r; c.notes.push_back({c.seq, 3, r, pl}); }
    else c.notes.push_back({c.seq, 5, old, pl});
    c.doubt = 0; c.good = c.seq; b.use(c.rule);
}
static double model_learn(Core &c, Body &b,""")
put("for (Body *b : c->bodies) { if (b->model", "for (Body *b : c->bodies) { b->use(0); for (Rule *q : b->rules) delete q; if (b->model")
put("b->blind.init(hb, c->Z, c->F, O); c->bodies.push_back(b);", "b->blind.init(hb, c->Z, c->F, O); b->rules.push_back(new Rule); c->bodies.push_back(b);")
put("Body &b = *c->bodies[body]; double loss = -1;", "Body &b = *c->bodies[body]; if (WAY) { where(*c, b, s, train != 0); if (WAY < 3) choose(*c, b); } double loss = -1;")
put("Body &b = *c->bodies[body]; Fac &m = *b.model; const int Z = c->Z, F = m.F,", "Body &b = *c->bodies[body]; b.use(c->rule); Fac &m = *b.model; const int Z = c->Z, F = m.F,")
put("c->za.assign(zafter, zafter + c->Z); errs[0] =", "c->za.assign(zafter, zafter + c->Z); b.use(c->rule); if (WAY && WAY != 3) judge(*c, b, z, a, dneeds); errs[0] =")
put("x.feel = !c->see; c->relM", "x.feel = !c->see; x.rule = c->rule; c->relM")
put("if (c->since > 0) { for (size_t k = 0; k < W; k++) if (c->pool[c->whole(k)].seq >= c->since) {", "auto lives = [&](int i) { const Entry &e = c->pool[i]; return e.seq >= c->since && e.rule >= 0; }; if (c->since > 0 || c->dead > 0) { for (size_t k = 0; k < W; k++) if (lives(c->whole(k))) {")
put("cum[k] = s += c->pool[c->whole(k)].seq >= c->since ? c->pool[c->whole(k)].pri : 0.0;", "cum[k] = s += lives(c->whole(k)) ? c->pool[c->whole(k)].pri : 0.0;")
put("Body &b = enc(e); model_learn(", "Body &b = enc(e); b.use(e.rule); model_learn(")
put("Body &B = enc(e); const int N = B.N; td(", "Body &B = enc(e); B.use(e.rule); const int N = B.N; td(")
put("    Body &b = *c->bodies[c->pb]; const double k = c->slow, q = 1.0 - k;", "    Body &b = *c->bodies[c->pb]; b.use(c->rule); const double k = c->slow, q = 1.0 - k;")
s += """
API void pb_ways2(int way, double rate, double near, double strong, int enough, int fresh) { FRESH = fresh; WAY = way; RATE = rate; NEAR = near; STRONG = strong; ENOUGH = enough; }
API void pb_tell(Core *c, int r) { Body &b = *c->bodies[0]; b.use(c->rule); while ((int)b.rules.size() <= r) born(*c, b); c->rule = r; b.use(r); }   // way 3, from outside
API int64_t pb_notes(Core *c, int64_t *out) { int64_t *o = out; if (o) for (const Note &n : c->notes) { *o++ = n.seq; *o++ = n.what; *o++ = n.rule; *o++ = n.place; } return (int64_t)c->notes.size(); }
API int64_t pb_ratio(Core *c, double *o) { if (o) std::copy(c->ratio.begin(), c->ratio.end(), o); return (int64_t)c->ratio.size() / 4; }   // read only: moment, how wrong the rule in use was (1 = as wrong as expecting nothing), what his first need did
API void pb_now(Core *c, int64_t *o) { o[0] = c->rule; o[1] = c->at; o[2] = (int64_t)c->bodies[0]->rules.size(); o[3] = (int64_t)c->places.size(); o[4] = c->judged; }
API void pb_day(Core *from, Core *to) { to->look = from->look; to->at = from->at; to->rule = from->rule; }     // the one who takes the exam begins every room as he was that day
API void pb_rules_copy(Core *from, Core *to) {                                                                // ... and knows the rules and the places he knows (rule 0 lies in the Python arrays)
    Body &a = *from->bodies[0], &b = *to->bodies[0]; a.use(0); b.use(0); while (b.rules.size() < a.rules.size()) born(*to, b); for (size_t r = 1; r < a.rules.size(); r++) b.rules[r]->w = a.rules[r]->w;
    to->places = from->places; a.use(from->rule); pb_day(from, to); }
"""
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import keep
    print("built", keep.make())
