"""Makes core.cpp of this folder: the engine of studies/rest with one change that can be switched off.
His "head" = the 24 inner numbers that hold what he just saw and did (and the slow copy of them his curiosity uses). What he has learned is something else and is not touched here.
  pb_head(0)     as before: whatever was in his head goes on when another rule takes over
  pb_head(1)     clear: when another rule takes over, his head begins at zero again, as in a newborn
  pb_head(2)     old head: when a rule he knows takes over, the head comes back that he had when that rule last worked for him. Kept: one head for each rule, written at every step at which the rule in use is trusted in the place where he is (told Bobs have no trust: at every step)
  pb_head(3)     the head of the place: every place he knows keeps, beside its look, the middle of the heads he had there; when another rule takes over, he gets the head of the place he sees
  pb_written(r)  read only: the moment at which the head of rule r was last written (way 2)
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "rest" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)


s = "// MADE BY build_core.py (studies/head): the engine below; his head when another rule takes over. Do not edit by hand.\n//\n" + s
put("static int REST = 0;", "static int HEAD = 0; static int REST = 0;")
put("if (WAY < 3) choose(*c, b); } double loss = -1;", """if (WAY < 3) choose(*c, b); }
    if (HEAD && c->rule != c->had) {
        double *x = const_cast<double *>(h), *y = const_cast<double *>(hs); const bool old = HEAD == 2 && c->rule < (int)c->heads.size() && !c->heads[c->rule].empty();
        if (HEAD == 1) { std::fill(x, x + c->Z, 0.0); std::fill(y, y + c->Z, 0.0); } else if (old) { std::copy(c->heads[c->rule].begin(), c->heads[c->rule].end(), x); std::copy(c->slows[c->rule].begin(), c->slows[c->rule].end(), y); }
        const bool place = HEAD == 3 && c->at >= 0 && !c->places[c->at].head.empty(); if (place) { std::copy(c->places[c->at].head.begin(), c->places[c->at].head.end(), x); std::copy(c->places[c->at].slow.begin(), c->places[c->at].slow.end(), y); }
        if (HEAD == 1 || old || place) { c->win.clear(); c->times++; }
    }
    c->had = c->rule; double loss = -1;""")
put("code(*c, b, b.slowW, b.slowb, c->gs, s, prev, d, hs, hsn, nullptr); return loss;", """code(*c, b, b.slowW, b.slowb, c->gs, s, prev, d, hs, hsn, nullptr);
    if (HEAD == 2 && (WAY == 3 || trust(*c, c->at, c->rule) >= 0.5)) { if ((int)c->heads.size() <= c->rule) { c->heads.resize(c->rule + 1); c->slows.resize(c->rule + 1); } c->heads[c->rule].assign(hn, hn + c->Z); c->slows[c->rule].assign(hsn, hsn + c->Z); if ((int)c->written.size() <= c->rule) c->written.resize(c->rule + 1, -1); c->written[c->rule] = c->seq; }
    if (HEAD == 3 && train && c->at >= 0) { Place &q = c->places[c->at]; if (q.head.empty()) { q.head.assign(c->Z, 0.0); q.slow.assign(c->Z, 0.0); } q.heads = std::min(q.heads + 1, 1000.0); for (int i = 0; i < c->Z; i++) { q.head[i] += (hn[i] - q.head[i]) / q.heads; q.slow[i] += (hsn[i] - q.slow[i]) / q.heads; } }
    return loss;""")
put("to->rule = from->rule; }", "to->rule = to->had = from->rule; to->heads = from->heads; to->slows = from->slows; }")
put("struct Core {", "struct Core { int had = 0; int64_t times = 0; std::vector<Vec> heads, slows; std::vector<long long> written;")
put("struct Place {", "struct Place { Vec head, slow; double heads = 0;")
s += """API void pb_head(int how) { HEAD = how; }
API int64_t pb_written(Core *c, int r) { return r < (int)c->written.size() ? c->written[r] : -1; }
API int64_t pb_times(Core *c) { return c->times; }
"""
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import head
    print("built", head.make())
