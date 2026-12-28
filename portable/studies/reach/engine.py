"""The engine of this study: the one of quiet_wires (the first parent's) with one thing more, how far back a mistake reaches. Bob himself (portable/core, portable/fast, Config) is not changed.
Today: every 16 steps his senses part learns from the mistakes of the last 16 steps, and each mistake changes only what he did with his senses inside these 16 steps.
  pb_reach(n)   the same mistakes, counted once each, at the same moments and with the same step; but a mistake reaches back over up to n steps (16 = today, to the last bit). Clearing it (another body, no learning) clears all of it
Nothing about places, food or time is said to him.
  pb_probe      reads the slopes of the window as it is; only the check uses it
  python engine.py       builds it"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable.fast import build  # noqa: E402

LIB = HERE.parents[1] / "output" / "reach_engine" / build.LIB.name
S = (HERE.parent / "quiet_wires" / "core.cpp").read_text(encoding="utf-8")


def put(old, new):
    global S
    assert S.count(old) == 1, (S.count(old), old)
    S = S.replace(old, new)


put("    std::vector<Win> win; Vec h0;", "    std::vector<Win> win; Vec h0; std::vector<Vec> hb; int reach = 0, since = 0;                               // hb: his inner state before each moment of the window")
put("const std::vector<Win> &win, const Vec &h0, double part) {", "const std::vector<Win> &win, const Vec &h0, double part, int from = 0) {")
put("    for (int i = 0; i + 1 < n; i++) { b.dec.fwd(", "    const int m = n - 1 - from;                                                                                 // mistakes from moment `from` on are counted\n    for (int i = from; i + 1 < n; i++) { b.dec.fwd(")
put("const double k = part * 2.0 / ((double)O * (n - 1));", "const double k = part * 2.0 / ((double)O * m);")
put("    return n > 1 ? loss / (n - 1) : 0.0;", "    return m > 0 ? loss / m : 0.0;")
put("window_grads(c, b, c.win, c.h0, 1.0);", "window_grads(c, b, c.win, c.h0, 1.0, std::max(0, (int)c.win.size() - c.bptt));")
put("f * c.lr); c.win.clear(); return loss;", "f * c.lr);\n"
    "    const int n = (int)c.win.size(), keep = std::min(n, std::max(0, c.reach - c.bptt)); c.win.erase(c.win.begin(), c.win.begin() + (n - keep)); c.hb.erase(c.hb.begin(), c.hb.begin() + (n - keep)); if (keep) c.h0 = c.hb[0]; c.since = 0; return loss;")
put("API void pb_clear_window(Core *c) { c->win.clear(); }", "API void pb_clear_window(Core *c) { c->win.clear(); c->hb.clear(); c->since = 0; }\nAPI void pb_reach(Core *c, int n) { c->reach = n; }\n"
    "API double pb_probe(Core *c, int body, double *out) { Body &b = *c->bodies[body]; for (P *p : c->gps) p->zero(); for (P *p : b.ps) p->zero(); const double l = window_grads(*c, b, c->win, c->h0, 1.0, std::max(0, (int)c->win.size() - c->bptt));\n"
    "    for (P *p : c->gps) for (double g : p->g) *out++ = g; return l; }                                         // for the check of the slopes only")
put("c->win.push_back({Vec(s, s + b.S), Vec(d, d + b.N), prev});", "c->win.push_back({Vec(s, s + b.S), Vec(d, d + b.N), prev}); c->hb.emplace_back(h, h + c->Z); c->since++;")
put("if (train && (int)c->win.size() >= c->bptt) loss = learn_window(*c, b, body); if (!train) c->win.clear();", "if (train && c->since >= c->bptt) loss = learn_window(*c, b, body); if (!train) pb_clear_window(c);")

if __name__ == "__main__":
    LIB.parent.mkdir(parents=True, exist_ok=True)
    (LIB.parent / "core.cpp").write_text(S, encoding="utf-8", newline="\n")
    build.HERE = LIB.parent
    print("built", build.build(LIB))
