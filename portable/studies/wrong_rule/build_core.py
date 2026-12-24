"""Makes core.cpp of this folder: the engine of studies/come_home (today's Bob when all its switches are off) plus two switches, both off by default.
  pb_since(s)   he relives only moments from number s on (his newer days); older ones stay in his memory but are not relived
  pb_half(1)    every second moment his scorer relives comes from his newest 500 (his predictor does that already for half of its moments; the scorer takes all its moments evenly from the whole memory)
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "come_home" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)


put("// MADE BY build_core.py (studies/come_home)", "// MADE BY build_core.py (studies/wrong_rule): the engine below plus pb_since and pb_half. Do not edit by hand.\n//\n// MADE BY build_core.py (studies/come_home)")
put("bool see = false, food = false, guest = false;", "bool see = false, food = false, guest = false; long long since = 0; bool half = false;")
put("API void pb_clear_window(Core *c) { c->win.clear(); }", "API void pb_clear_window(Core *c) { c->win.clear(); }\nAPI void pb_since(Core *c, int64_t s) { c->since = s; }\nAPI void pb_half(Core *c, int on) { c->half = on != 0; }")
i = s.index("API void pb_learn3")
head, t = s[:i], s[i:]


def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a)
    t = t.replace(a, b)


sub("Vec zt(c->Z), z1(c->Z), dn(64);", "Vec zt(c->Z), z1(c->Z), dn(64);\n    std::vector<int> may; size_t nr = 0; if (c->since > 0) { for (size_t k = 0; k < W; k++) if (c->pool[c->whole(k)].seq >= c->since) { may.push_back(c->whole(k)); if (k < c->nrec()) nr++; } }   // the moments he may relive; the recent ones come first")
sub("pick[i] = c->recent[c->head + rec[ir++]]; continue;", "pick[i] = may.empty() ? c->recent[c->head + rec[ir++]] : may[rec[ir++] % nr]; continue;")
sub("cum[k] = s += c->pool[c->whole(k)].pri; }", "cum[k] = s += c->pool[c->whole(k)].seq >= c->since ? c->pool[c->whole(k)].pri : 0.0; }")
sub("const Entry &e = c->pool[c->whole((size_t)uni[i])];", "const Entry &e = c->pool[c->half && i % 2 == 0 ? c->recent[c->head + (size_t)uni[i] % c->nrec()] : may.empty() ? c->whole((size_t)uni[i]) : may[(size_t)uni[i] % may.size()]];")
s = head + t
# pb_mix(cells, weights, starts, k, scorer): cells that mix his inner picture (added 24 Dec, look 6). Off by default (0 cells).
put("static int FM = 0;", "static int MG = 0, MK = 0, MV = 0; static Vec MW, MB;\nstatic int FM = 0;")
put("API void pb_cells(int n) { FM = n; }", "API void pb_cells(int n) { FM = n; }\nAPI void pb_mix(int n, const double *W, const double *b, int k, int scorer) { MG = n; MK = k; MV = scorer; MW.assign(W, W + (n ? n * 24 : 0)); MB.assign(b, b + n); }   // for the next brain: n fixed cells; k = 0: all speak (tanh), else only the k strongest")
put("long long since = 0; bool half = false;", "long long since = 0; bool half = false; int G = 0, gk = 0; bool gv = false; Vec gW, gb;")
put("struct Tape { Vec x, h, r, z, n; };", "struct Tape { Vec x, h, r, z, n; };\nstatic void mixed(const Vec &W, const Vec &b, int Z, int G, int k, const double *z, Vec &out) {   // his picture, and behind it what the mixing cells make of it\n    out.resize(Z + G); std::copy(z, z + Z, out.begin()); if (!G) return; double *g = out.data() + Z; vm(z, W.data(), Z, G, g); add(g, b.data(), G);\n    if (!k) { for (int i = 0; i < G; i++) g[i] = std::tanh(g[i]); return; }\n    Vec s(g, g + G); std::nth_element(s.begin(), s.begin() + (G - k), s.end()); const double cut = s[G - k]; for (int i = 0; i < G; i++) g[i] = std::max(g[i] - cut, 0.0); }")
put("const int fm = FM ? FM : c->F; c->model.init(mo, Z, c->Ad, fm, Z); c->value.init(va, Z, fm, 1); return c;", "const int fm = FM ? FM : c->F; c->G = MG; c->gk = MK; c->gv = MV != 0; c->gW = MW; c->gb = MB; c->model.init(mo, Z + c->G, c->Ad, fm, Z); c->value.init(va, Z + (c->gv ? c->G : 0), fm, 1); return c;")
put("b->sn[0] = mk(hd, 4, 2, (c->Z + c->Ad) * N);", "b->sn[0] = mk(hd, 4, 2, (c->Z + c->G + c->Ad) * N);")
put("S = Z + c.Ad; double zn[256], dn[64], s[64];", "S = Z + c.G + c.Ad; double zn[256], dn[64], s[64]; Vec pic; mixed(c.gW, c.gb, Z, c.G, c.gk, z, pic); z = pic.data();")
put("double v = 0, p = 0; if (!term) V.fwd(zn, &v);", "double v = 0, p = 0; Vec q1, q2; if (c.gv) { mixed(c.gW, c.gb, c.Z, c.G, c.gk, z, q1); mixed(c.gW, c.gb, c.Z, c.G, c.gk, zn, q2); z = q1.data(); zn = q2.data(); } if (!term) V.fwd(zn, &v);")
put("Ad = c->Ad; int calls = 0; Vec al(A * F)", "Ad = c->Ad, ZG = Z + c->G; int calls = 0; Vec pic, pv; Vec al(A * F)")
put("lin(m.q[0], m.q[1], pz, Z, F, zl.data()); vm(pz, m.q[6].p, Z, Z, sz.data()); vm(pz, b.sn[0].p, Z, N, sn.data());", "mixed(c->gW, c->gb, Z, c->G, c->gk, pz, pic); lin(m.q[0], m.q[1], pic.data(), ZG, F, zl.data()); vm(pic.data(), m.q[6].p, ZG, Z, sz.data()); vm(pic.data(), b.sn[0].p, ZG, N, sn.data());")
put("addvm(e, m.q[6].p + Z * Z, Ad, Z, t);", "addvm(e, m.q[6].p + ZG * Z, Ad, Z, t);")
put("addvm(e, b.sn[0].p + Z * N, Ad, N, u);", "addvm(e, b.sn[0].p + ZG * N, Ad, N, u);")
put("b.value->fwd(k.z, &v);", "if (c->gv) { mixed(c->gW, c->gb, Z, c->G, c->gk, k.z, pv); b.value->fwd(pv.data(), &v); } else b.value->fwd(k.z, &v);")
# cells that learn (arm LEARNED of the fly test): the mixtures are learned like every other weight of the predictor. Off by default.
put("static int MG = 0, MK = 0, MV = 0;", "static int ML = 0; API void pb_mix_learn(int on) { ML = on; }   // for the next brain: its cells learn (only with k = 0)\nstatic int MG = 0, MK = 0, MV = 0;")
put("Vec gW, gb;", "Vec gW, gb; bool gl = false; Vec gT, gG, gM, gV; P gP[2]; std::vector<P *> gPs; long long gst = 0;")
put("c->gb = MB; c->model.init(", "c->gb = MB; c->gl = ML && c->G; if (c->gl) { const int nW = Z * c->G, nb = c->G; c->gM.assign(nW + nb, 0.0); c->gV.assign(nW + nb, 0.0); for (int i = 0; i < 2; i++) { P &q = c->gP[i]; q.p = i ? c->gb.data() : c->gW.data(); q.m = c->gM.data() + (i ? nW : 0); q.v = c->gV.data() + (i ? nW : 0); q.n = i ? nb : nW; q.g.assign(q.n, 0.0); c->gPs.push_back(&q); } } c->model.init(")
put("m.facback();\n    if (!c.food) adam(m.ps, m.step, c.lr);", "m.facback();\n    if (c.gl) { const int G = c.G, ZG = Z + G; Vec di(ZG, 0.0); addmv(m.dz.data(), m.q[0].p, ZG, F, di.data()); addmv(zn, m.q[6].p, ZG, Z, di.data()); addmv(dn, b.sn[0].p, ZG, N, di.data()); for (int j = 0; j < G; j++) di[Z + j] *= 1.0 - pic[Z + j] * pic[Z + j]; for (P *p : c.gPs) p->zero(); back(c.gP[0], c.gP[1], pic.data(), di.data() + Z, Z, G); adam(c.gPs, c.gst, c.lr); }\n    if (!c.food) adam(m.ps, m.step, c.lr);")
put("API void pb_since(", "API void pb_mix_copy(Core *from, Core *to) { to->gW = from->gW; to->gb = from->gb; if (to->gl) { to->gP[0].p = to->gW.data(); to->gP[1].p = to->gb.data(); } }   // the one who takes the exam gets the cells as they are now\nAPI void pb_mix_read(Core *c, double *W, double *b, double *g) { std::copy(c->gW.begin(), c->gW.end(), W); std::copy(c->gb.begin(), c->gb.end(), b); if (g && c->gl) std::copy(c->gP[0].g.begin(), c->gP[0].g.end(), g); }   // only for checks\nAPI void pb_since(")
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import wrong
    print("built", wrong.make())
