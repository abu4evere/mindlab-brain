"""Makes core.cpp of this study out of studies/quiet_wires/core.cpp and builds the engine. Bob himself is not changed.
New: pb_practise(c, n, idx). His imagination alone (what a move makes of the picture, and of his hunger) goes once more over n of his own memories, idx = which of those he keeps. Nothing else in him learns from it: not his eyes, not what he expects.
     pb_through(c, body, n, S, D, prev, h, Z, v). His last n moments in a row (what he smelled, how his hunger had changed, his move before) seen once more with his present eyes, from the inner state h; Z = his pictures, v = what he expects of each. Nothing is learned.
  python build_core.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable.fast import build  # noqa: E402

LIB = HERE.parents[1] / "output" / "picture_engine" / ("v2_" + build.LIB.name)

if __name__ == "__main__":
    S = (HERE.parent / "quiet_wires" / "core.cpp").read_text(encoding="utf-8")
    old = "API int pb_dreamt(Core *c)"
    assert S.count(old) == 1
    S = "// MADE BY build_core.py (studies/picture): the engine below plus pb_practise.\n" + S.replace(old, """API void pb_practise(Core *c, int n, const int64_t *idx) {
    Flush fz; Vec zt(c->Z), z1(c->Z), dn(64);
    for (int i = 0; i < n; i++) { const Entry &e = c->pool[c->whole((size_t)idx[i])]; Body &b = *c->bodies[e.body]; peek(*c, b, e.s.data(), e.prev, e.d.data(), e.h.data(), zt.data());
        for (int j = 0; j < b.N; j++) dn[j] = e.needs2[j] - e.needs[j]; peek(*c, b, e.s2.data(), e.a, dn.data(), zt.data(), z1.data()); const double r = b.rel[e.a]; const char h = b.has[e.a]; model_learn(*c, b, zt.data(), e.a, z1.data(), dn.data()); b.rel[e.a] = r; b.has[e.a] = h; }
}
API void pb_through(Core *c, int body, int n, const double *S, const double *D, const int64_t *prev, const double *h, double *Z, double *v) {
    Flush fz; Body &b = *c->bodies[body]; const double *at = h; for (int i = 0; i < n; i++) { peek(*c, b, S + (size_t)i * b.S, (int)prev[i], D + (size_t)i * b.N, at, Z + (size_t)i * c->Z); at = Z + (size_t)i * c->Z; b.value->fwd(at, v + i); }
}
""" + old)
    (HERE / "core.cpp").write_text(S, encoding="utf-8", newline="\n")
    LIB.parent.mkdir(parents=True, exist_ok=True)
    build.HERE = HERE
    print("built", build.build(LIB))
