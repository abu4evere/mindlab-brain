"""Makes core.cpp of this folder: the engine of studies/glance with two changes, each of which can be switched off, and one thing to read.
  pb_bar(known, unknown)   when he looks at a place, how good another rule's record there must be before he takes it: `known` if he also knows how the rule in use does there, `unknown` if he does not (before: 4 of the last 5 in both cases)
  pb_record(long, back, each)   long: how many of the last bites in a place he remembers for every rule (before: 5). back: when he finds out that this is a new place, the bites of the last `back` moments are counted there and no longer in the
                           place he still thought he was in (before: 0, they stayed). each: in the exam he begins every room with the records of that day (before: what he lost in one room stayed lost in the next)
  pb_settle(on)            his senses part and in-and-out part learn only until he makes his first own second rule; from then on they stay as they are. Nobody tells him when
  pb_trusts                read only: for every place how often he was there and how every rule did there
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "glance" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)


s = "// MADE BY build_core.py (studies/settle): the engine below; a fairer bar for an old rule, and senses that settle. Do not edit by hand.\n//\n" + s
put("static int STILL = 0, GLANCE = 0,", "static double BAR = 0.79, BAR0 = 0.79; static int SETTLE = 0, STILL = 0, GLANCE = 0,")
put("double best = 0.79; int r = -1;", "double best = mine < 0 ? BAR0 : BAR; int r = -1;")
put("if (!c.food && !STILL) {", "if (!c.food && !STILL && !(SETTLE && b.rules.size() > 1)) {")
put("static int SETTLE = 0,", "static int LONG = 5, BACK = 0, EACH = 0; static int SETTLE = 0,")
put("struct Judged { int place;", "struct Judged { int place; long long seq = 0;")
put("if (h.size() > 5) h.erase(h.begin());", "if ((int)h.size() > LONG) h.erase(h.begin());")
put("if (k >= 4) { p.worked[r] = 1;", "if (k >= 4 && k >= 0.79 * h.size()) { p.worked[r] = 1;")
put("Judged j; j.place = c.at;", "Judged j; j.place = c.at; j.seq = c.seq;")
put("p = (int)c.places.size() - 1; }", """p = (int)c.places.size() - 1;
        if (BACK) for (size_t i = c.last.size(); i-- > 0;) { Judged &j = c.last[i]; if (c.seq - j.seq > BACK || j.place == p) continue; Place &from = c.places[j.place], &to = c.places[p]; to.past.resize(std::max(to.past.size(), j.ok.size())); to.worked.resize(to.past.size(), 0);
            for (size_t r = 0; r < j.ok.size(); r++) { if (r < from.past.size() && !from.past[r].empty()) from.past[r].pop_back(); to.past[r].insert(to.past[r].begin(), j.ok[r]); } j.place = p; } }""")
put("API void pb_day(Core *from, Core *to) {", "API void pb_day(Core *from, Core *to) { if (EACH) to->places = from->places;")
s += """API void pb_record(int len, int back, int each) { LONG = len; BACK = back; EACH = each; }
API void pb_bar(double known, double unknown) { BAR = known; BAR0 = unknown; }
API void pb_settle(int on) { SETTLE = on; }
API int64_t pb_trusts(Core *c, double *o) { const int n = (int)c->bodies[0]->rules.size(); if (o) for (const Place &p : c->places) { *o++ = p.n; *o++ = (double)p.seen; for (int r = 0; r < n; r++) { int k = 0; if (r < (int)p.past.size()) for (char x : p.past[r]) k += x; *o++ = r < (int)p.past.size() ? (double)p.past[r].size() : 0.0; *o++ = k; } } return (int64_t)c->places.size() * (2 + 2 * n); }
"""
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import settle
    print("built", settle.make())
