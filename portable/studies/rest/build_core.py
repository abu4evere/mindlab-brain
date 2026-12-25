"""Makes core.cpp of this folder: the engine of studies/settle with one change that can be switched off, and one thing to read.
  pb_rest(on)     a rule he is not using rests: relived moments that belong to another rule than the one in use teach nothing (before: they went on teaching the rule they belong to, also while he is away)
  pb_taught       read only: how many relived moments taught the rule in use, and how many another rule
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "settle" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)


s = "// MADE BY build_core.py (studies/rest): the engine below; a rule he is not using can rest. Do not edit by hand.\n//\n" + s
put("static int SETTLE = 0, STILL = 0,", "static int REST = 0; static int64_t TAUGHT[2] = {0, 0}; static int SETTLE = 0, STILL = 0,")
put("const Entry &e = c->pool[pick[i]]; c->relM[e.seq]++;", "const Entry &e = c->pool[pick[i]]; TAUGHT[e.rule != c->rule]++; if (REST && e.rule != c->rule) continue; c->relM[e.seq]++;")
put("if (!e.feel) continue; c->relV[e.seq]++;", "if (!e.feel || (REST && e.rule != c->rule)) continue; c->relV[e.seq]++;")
s += """API void pb_rest(int on) { REST = on; TAUGHT[0] = TAUGHT[1] = 0; }
API void pb_taught(int64_t *o) { o[0] = TAUGHT[0]; o[1] = TAUGHT[1]; }
"""
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import rest
    print("built", rest.make())
