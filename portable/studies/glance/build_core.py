"""Makes core.cpp of this folder: the engine of studies/keep_rule with three changes, each of which can be switched off.
  pb_glance(on, real)   on = 1: he knows a place again at first glance. As before he founds a new place when his averaged view (`rate`) is further than `near` from every place he knows. But which of his known places this is he
                        now judges by what he sees in this very moment (the place whose middle is nearest). A place counts as known after `real` moments; until then it is simply "the new place".
                        And when a rule fails where it had held, he stops trusting it in that place and in the places he saw in the last 100 moments (a room often counts as a few places for him), not everywhere.
                        (First try: only in that place. Then he went back and forth between two rules, step by step, whenever one room was two places for him: first_out_v1.txt.)
  pb_still(on)          a mark, from outside: the senses part and the in-and-out part stop learning from now on (to see whether the rest of the forgetting sits there)
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "keep_rule" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)


s = "// MADE BY build_core.py (studies/glance): the engine below; he knows a place again at first glance. Do not edit by hand.\n//\n" + s
put("static void adam(std::vector<P *> &ps,", "static int STILL = 0, GLANCE = 0, REAL = 30, RECENT = 100;\nstatic void adam(std::vector<P *> &ps,")
put("    if (!c.food) { adam(c.gps, c.gstep, c.lr); adam(b.ps, b.step, c.lr); }", "    if (!c.food && !STILL) { adam(c.gps, c.gstep, c.lr); adam(b.ps, b.step, c.lr); }")
put("    c.at = p;\n", """    if (GLANCE && p >= 0 && c.places[p].n >= REAL) { best = 1e300; for (size_t k = 0; k < c.places.size(); k++) if (c.places[k].n >= REAL) { double d = 0; for (int i = 0; i < b.S; i++) { const double e = s[i] - c.places[k].mu[i]; d += e * e; } if (d < best) { best = d; p = (int)k; } } }
    c.at = p;
""")
put("std::vector<char> worked; };", "std::vector<char> worked; long long seen = -1000000000; };")
put("    c.at = p;\n}", "    c.at = p; if (learning && p >= 0) c.places[p].seen = c.seq;\n}")
put("static void lose(Core &c, int r) { for (Place &q : c.places) if (r < (int)q.past.size()) q.past[r].clear(); }", "static void lose(Core &c, int r, int place) { for (size_t i = 0; i < c.places.size(); i++) { const long long ago = c.seq - c.places[i].seen; if (!GLANCE || (int)i == place || (ago >= 0 && ago < RECENT)) if (r < (int)c.places[i].past.size()) c.places[i].past[r].clear(); } }")
put("lose(c, c.rule);", "lose(c, c.rule, c.at);")
put("lose(c, old);", "lose(c, old, pl);", 3)
s += """API void pb_glance(int on, int real) { GLANCE = on; REAL = real; }
API void pb_still(int on) { STILL = on; }
"""
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import glance
    print("built", glance.make())
