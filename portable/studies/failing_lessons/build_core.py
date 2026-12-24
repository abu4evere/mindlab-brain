"""Makes core.cpp of this folder: the engine of studies/wrong_rule plus two things, both without effect until they are used.
  pb_rest(flags, n)   single moments rest: they stay in his memory but he does not relive them (pb_since rests all moments before one day; this rests any)
  pb_big(line)        read only: the moments in his memory where his need moved more than `line`, his picture of them as he sees them today, and what his senses said
python build_core.py writes core.cpp and builds the engine."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
s = (HERE.parent / "wrong_rule" / "core.cpp").read_text(encoding="utf-8").replace("\r\n", "\n")


def put(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)


put("// MADE BY build_core.py (studies/wrong_rule)", "// MADE BY build_core.py (studies/failing_lessons): the engine below plus pb_rest and pb_big. Do not edit by hand.\n//\n// MADE BY build_core.py (studies/wrong_rule)")
put("long long since = 0; bool half = false;", "long long since = 0; bool half = false; std::vector<char> rest; bool rests = false; bool awake(const Entry &e) const { return e.seq >= since && !(rests && e.seq < (long long)rest.size() && rest[e.seq]); }")
put("API void pb_since(Core *c, int64_t s) { c->since = s; }", """API void pb_since(Core *c, int64_t s) { c->since = s; }
API void pb_rest(Core *c, const uint8_t *f, int64_t n) { c->rest.assign(f, f + n); c->rests = std::find(c->rest.begin(), c->rest.end(), 1) != c->rest.end(); }
API int64_t pb_big(Core *c, double line, int64_t max, int64_t *seq, double *did, int *a, double *z, double *view) {   // first need only
    Flush fz; int64_t n = 0; const size_t W = c->nrec() + c->heap.size(); Vec out(c->Z);
    for (size_t k = 0; k < W && n < max; k++) { const Entry &e = c->pool[c->whole(k)]; const double d = e.needs2[0] - e.needs[0]; if (std::fabs(d) <= line) continue;
        peek(*c, *c->bodies[e.body], e.s.data(), e.prev, e.d.data(), e.h.data(), out.data()); seq[n] = e.seq; did[n] = d; a[n] = e.a; std::copy(out.begin(), out.end(), z + n * c->Z); std::copy(e.s.begin(), e.s.end(), view + n * e.s.size()); n++; }
    return n; }""")
i = s.index("API void pb_learn3")
head, t = s[:i], s[i:]


def sub(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a)
    t = t.replace(a, b)


sub("if (c->since > 0) { for", "if (c->since > 0 || c->rests) { for")
sub("if (c->pool[c->whole(k)].seq >= c->since) {", "if (c->awake(c->pool[c->whole(k)])) {")
# with pb_rest the dice of the whole memory are spread evenly over the moments that are awake; pb_since keeps its old way (looks 2 and 12)
sub("may[rec[ir++] % nr]", "may[c->rests && nr ? (size_t)rec[ir++] * nr / c->nrec() : rec[ir++] % nr]")
sub("cum[k] = s += c->pool[c->whole(k)].seq >= c->since ?", "cum[k] = s += c->awake(c->pool[c->whole(k)]) ?")
sub("may[(size_t)uni[i] % may.size()]", "may[c->rests ? (size_t)uni[i] * may.size() / W : (size_t)uni[i] % may.size()]")
s = head + t
(HERE / "core.cpp").write_text(s, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    import fail
    print("built", fail.make())
