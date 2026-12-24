"""Makes core.cpp of this folder: the engine of "the cure for forgetting" (today's Bob when all its switches are off) plus two switches, both off by default.
  pb_lesson(see, food)   see = 1: what he meets now he only sees, he does not feel it. It teaches him how the world looks after a move (senses part, predictor) and nothing
                         about needs and values. Moments he only saw leave his memory first.   food = 1: senses part and predictor stand still, only need head and scorer learn.
  pb_guest(guest, feel)  for a single moment inside a life (added for look 4): guest = 1: this moment is not from his own life and leaves his memory first; feel = 0: as see = 1.
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "forgetting_cure" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)


put('// STUDY COPY for "the cure for forgetting"', '// MADE BY build_core.py (studies/come_home): the engine below plus pb_lesson. Do not edit by hand.\n//\n// STUDY COPY for "the cure for forgetting"')
put("bool term; double pri; long long seq; };", "bool term; double pri; long long seq; char own = 1, feel = 1; };")
put("bool even = false, fresh = false;", "bool even = false, fresh = false; bool see = false, food = false, guest = false;")
put("struct Win { Vec s, d; int a; };", "struct Win { Vec s, d; int a; bool feel; };")
put("c->win.push_back({Vec(s, s + b.S), Vec(d, d + b.N), prev});", "c->win.push_back({Vec(s, s + b.S), Vec(d, d + b.N), prev, !c->see});")
put("const Entry &x = pool[a], &y = pool[b]; return x.pri < y.pri", "const Entry &x = pool[a], &y = pool[b]; if (x.own != y.own) return x.own < y.own; return x.pri < y.pri")
put("d[j] = pred[j] - (j < b.S ? c.win[i + 1].s[j] : c.win[i + 1].d[j - b.S]);", "d[j] = !c.win[i + 1].feel && j >= b.S ? 0.0 : pred[j] - (j < b.S ? c.win[i + 1].s[j] : c.win[i + 1].d[j - b.S]);")
put("adam(c.gps, c.gstep, c.lr); adam(b.ps, b.step, c.lr); c.win.clear();", "if (!c.food) { adam(c.gps, c.gstep, c.lr); adam(b.ps, b.step, c.lr); } c.win.clear();")
put("const double *zt, const double *dt) {      // ActionModel.learn", "const double *zt, const double *dt, bool feel = true) {      // ActionModel.learn")
put("for (int j = 0; j < N; j++) dn[j] -= dt[j];\n", "for (int j = 0; j < N; j++) dn[j] = feel ? dn[j] - dt[j] : 0.0;\n")
put("adam(m.ps, m.step, c.lr); adam(b.hp, b.hstep, c.lr);", "if (!c.food) adam(m.ps, m.step, c.lr); if (feel) adam(b.hp, b.hstep, c.lr);")
put("API void pb_clear_window(Core *c) { c->win.clear(); }", "API void pb_clear_window(Core *c) { c->win.clear(); }\nAPI void pb_lesson(Core *c, int see, int food) { c->see = see != 0; c->food = food != 0; c->guest = c->see; c->win.clear(); }\nAPI void pb_guest(Core *c, int guest, int feel) { c->guest = guest != 0; c->see = feel == 0; }")
i = s.index("API void pb_learn1"); j = s.index("API void pb_learn2"); k = s.index("API int64_t pb_memory"); m = s.index("API void pb_learn3")
one, two, three = s[i:j], s[j:k], s[m:]


def sub(t, a, b):
    assert t.count(a) == 1, (t.count(a), a, t)
    return t.replace(a, b)


import re
r = re.search(r"errs\[0\] = model_learn\((.*?)\);", one)
one = one.replace(r.group(0), f"errs[0] = model_learn({r.group(1)}, !c->see);")
one = sub(one, "adam(b.act.ps, b.act.step, c->lr); adam(b.blind.ps, b.blind.step, c->lr);", "if (!c->see) { adam(b.act.ps, b.act.step, c->lr); adam(b.blind.ps, b.blind.step, c->lr); }")
r = re.search(r"td\(\*c, b, c->z\.data\(\).*?\);", two)
two = two.replace(r.group(0), "if (!c->see) " + r.group(0))
two = sub(two, "x.seq = c->seq++;", "x.seq = c->seq++; x.own = !c->guest; x.feel = !c->see;")
three = sub(three, "model_learn(*c, b, zt.data(), e.a, z1.data(), dn.data());", "model_learn(*c, b, zt.data(), e.a, z1.data(), dn.data(), e.feel != 0);")
three = sub(three, "const Entry &e = c->pool[c->whole((size_t)uni[i])]; ", "const Entry &e = c->pool[c->whole((size_t)uni[i])]; if (!e.feel) continue; ")
s = s[:i] + one + two + s[k:m] + three
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import home
    print("built", home.make())
