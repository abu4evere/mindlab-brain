"""Makes core.cpp of this folder: the engine of studies/head with two doors for us and nothing else. How he lives and learns is not touched.
  pb_rule_read(r, out)   read only: every wire of rule r (predictor, scorer, need head) and what the optimiser knows about it
  pb_rule_write(r, in)   from outside: puts them back
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "head" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")
s = "// MADE BY build_core.py (studies/before_notice): the engine below; two doors for us to read a rule and to put it back. Do not edit by hand.\n//\n" + s + """static std::vector<P *> wires(Body &b, std::vector<long long *> &t) { Fac &m = *b.model; Net &v = *b.value; std::vector<P *> q(m.ps); q.insert(q.end(), v.ps.begin(), v.ps.end()); q.insert(q.end(), b.hp.begin(), b.hp.end()); t = {&m.step, &v.step, &b.hstep}; return q; }
API int64_t pb_rule_read(Core *c, int r, double *o) { Body &b = *c->bodies[0]; const int was = b.cur; b.use(r); std::vector<long long *> t; int64_t n = 3; for (P *p : wires(b, t)) { n += 3 * (int64_t)p->n; if (o) for (const double *x : {p->p, p->m, p->v}) { std::copy(x, x + p->n, o); o += p->n; } } if (o) for (long long *k : t) *o++ = (double)*k; b.use(was); return n; }
API void pb_rule_write(Core *c, int r, const double *in) { Body &b = *c->bodies[0]; const int was = b.cur; b.use(r); std::vector<long long *> t; for (P *p : wires(b, t)) for (double *x : {p->p, p->m, p->v}) { std::copy(in, in + p->n, x); in += p->n; } for (long long *k : t) *k = (long long)*in++; b.use(was); }
"""
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import before
    print("built", before.make())
