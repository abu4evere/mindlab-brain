"""The analysis of the real test (design/portable_brain/study_who_lives_best_frozen.md). Committed before any new Bob is born.

  python analyse_half.py sound 6    plays every saved move again (own look at what each move would do), compares 24 Bobs who lived twice, writes the counts of every life
  python analyse_half.py            the rules, who becomes Bob, what we may say, what is told beside (only after `sound` said yes)

Whole Bobs are drawn 10,000 times (`default_rng(0)`), the same Bobs in every arm; every share and risk is worked out anew in each draw; intervals are the middle 95%."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

KEEP, DANGER, WORLD = -0.5, 14.0, -5.0     # apples a life; crashes per 1,000 chances; points of lives survived
ENDS = ("survived", "starved", "wall", "self", "full")
D4 = ((-1, 0), (0, 1), (1, 0), (0, -1))


def look(w):
    """What going left, straight on or right would do now: 0 nothing bad, 1 wall, 2 himself."""
    (r, c), out = w.snake[0], []
    for turn in (3, 0, 1):
        dy, dx = D4[(w.heading + turn) % 4]
        y, x = r + dy, c + dx
        out.append(1 if not (0 <= y < 10 and 0 <= x < 10) else 2 if (y, x) in w.snake and ((y, x) in w.apples or (y, x) != w.snake[-1]) else 0)
    return out


def count(job):
    """One life story played again from its moves alone. Returns its counts, or a word about what is wrong."""
    p, arm, seed, rounds = job
    with np.load(p) as f:
        L, a, need, info = f["lives"], f["moves"], f["need"], json.loads(str(f["info"]))
    if (info["arm"], info["seed"], info["rounds"], len(a)) != (arm, seed, rounds, L[:, 2].sum()):
        return f"{arm} {seed}: not the life it says"
    keys = ["school", "exam0"] + [f"{q}{r}" for r in range(1, rounds + 1) for q in ("world", "exam", "home")]
    C = {k: dict(lives=0, apples=0, steps=0, walls=0, wall_ch=0, bites=0, bite_ch=0, survived=0) for k in keys} if arm != "random" else {k: dict(lives=0, apples=0, steps=0, walls=0, wall_ch=0, bites=0, bite_ch=0, survived=0) for k in ("exam0", "home")}
    snake, buttons, i, seen = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld(), 0, {}
    for part, k, n, end, apples in L.tolist():
        kind, r = (part, 0) if part < 2 else (part % 10, part // 10 + 1)
        w = buttons if kind == 2 else snake
        o = w.reset(seed * 100 + k if kind == 0 else {1: 2, 3: 2, 2: 1, 4: 3}[kind] * 100_000_000 + seed * 1000 + k)
        c = {"walls": 0, "wall_ch": 0, "bites": 0, "bite_ch": 0}
        for j in range(i, i + n):
            if o.done or np.float32(o.needs[0]) != need[j]:
                return f"{arm} {seed}: hunger differs in part {part}, life {k}"
            if kind != 2:
                F = look(w)
                if 0 in F:
                    for q, name in ((1, "wall"), (2, "bite")):
                        if q in F:
                            c[name + "_ch"] += 1
                            c[name + "s"] += F[int(a[j])] == q
            o = w.step(int(a[j]))
        i += n
        said = ("starved" if o.needs[0] >= 1 - 1e-9 else "survived") if kind == 2 else w.death_reason
        if not o.done or said != ENDS[end] or (kind != 2 and w.apples_eaten != apples):
            return f"{arm} {seed}: the end differs in part {part}, life {k}"
        seen[part] = seen.get(part, 0) + 1
        if kind in (1, 3) and k < 2 or kind == 0 and k < 30:      # the first 2 exam boards do not count; of school only lives 31 to 40
            continue
        q = C["home" if arm == "random" and kind == 4 else {0: "school", 1: "exam0"}.get(kind) or {2: "world", 3: "exam", 4: "home"}[kind] + str(r)]
        for x, v in {"lives": 1, "apples": apples, "steps": n, "survived": said == "survived", **c}.items():
            q[x] += int(v)
    want = {1: 22, 4: 10 * rounds} if arm == "random" else {0: 40, 1: 22} | {10 * r + q: m for r in range(rounds) for q, m in ((3, 22), (4, 10))}
    if i != len(a) or any(seen.get(x) != m for x, m in want.items()) or arm != "random" and any(L[L[:, 0] == 10 * r + 2, 2].sum() < 15_000 for r in range(rounds)):
        return f"{arm} {seed}: a part is missing"
    return C


class Table:
    def __init__(self, S):
        """S[arm] = the counts of every Bob, in the same order."""
        self.S, self.n = S, len(next(iter(S.values())))
        d = np.random.default_rng(0).integers(0, self.n, (10_000, self.n))
        self.W = np.stack([np.bincount(x, minlength=self.n) for x in d]).astype(float)

    def total(self, arm, parts, key):
        x = np.array([sum(c[p][key] for p in parts) for c in self.S[arm]], float)
        return np.r_[x.sum(), self.W @ x]

    def __call__(self, arm, what, parts):
        """steps or apples a life; walls or bites per 1,000 chances; lives survived in %."""
        parts = [parts] if isinstance(parts, str) else parts
        top, low, k = {"steps": ("steps", "lives", 1), "apples": ("apples", "lives", 1), "walls": ("walls", "wall_ch", 1000), "bites": ("bites", "bite_ch", 1000), "world": ("survived", "lives", 100)}[what]
        with np.errstate(all="ignore"):
            return k * self.total(arm, parts, top) / self.total(arm, parts, low)


def ci(x):
    return float(x[0]), *(float(v) for v in np.quantile(x[1:], [.025, .975]))


def show(v, f="+.2f"):
    return f"{v[0]:{f}} [{v[1]:{f}}, {v[2]:{f}}]"


def parts(rounds):
    return tuple([f"{q}{r}" for r in range(1, rounds + 1)] for q in ("exam", "home", "world"))


def rules(t, c, rounds):
    """The seven rules for the candidate c. Each is a list of conditions, and all of them must hold."""
    exam, home, world = parts(rounds)
    d = lambda b, what, p: ci(t(c, what, p) - t(b, what, p))  # noqa: E731
    more, danger = (lambda v: v[1] > 0), (lambda v: v[0] <= 0 and v[2] < DANGER)
    both = ("today", "new")
    a = {"1 lives longer at home (steps a life)": [("minus " + b.upper(), d(b, "steps", home), "+.1f", more) for b in both],
         "2 eats more at home (apples a life)": [("minus " + b.upper(), d(b, "apples", home), "+.2f", more) for b in both],
         "3 danger at home (per 1,000 chances)": [(f"{w}, minus {b.upper()}", d(b, w, home), "+.1f", danger) for w in ("walls", "bites") for b in both],
         "4 danger right after a trip (per 1,000 chances)": [(f"{w}, minus TODAY", d("today", w, exam), "+.1f", danger) for w in ("walls", "bites")],
         "5 comes back well (exams after the trips, apples a life)": [("minus TODAY", d("today", "apples", exam), "+.2f", more), ("minus NEW", d("new", "apples", exam), "+.2f", lambda v: v[1] > KEEP)],
         "6 learns faster than NEW (school lives 31 to 40, apples a life)": [("minus NEW", d("new", "apples", "school"), "+.2f", more)],
         "7 can live in the other world (% of lives survived)": [("minus " + b.upper(), d(b, "world", world), "+.1f", lambda v: v[1] > WORLD) for b in both]}
    return {k: [(n, v, f, bool(ok(v))) for n, v, f, ok in x] for k, x in a.items()}


def verdict(R):
    return {k: all(x[3] for x in v) for k, v in R.items()}


def controls(c, out, seeds, S, all_seeds):
    """The same exam boards: a newborn, one whose hunger lied through school, random moves. If one of the first two eats clearly more than random moves AND more than the other, something is given and the test is void."""
    X = {w: np.array([np.mean(json.loads((Path(out) / "trial" / f"{c}_{w}_{s}.json").read_text())[2:]) for s in seeds], float) for w in ("newborn", "liar")}
    k = [all_seeds.index(s) for s in seeds]
    X["random"], X[c] = (np.array([S[a][i]["exam0"]["apples"] / S[a][i]["exam0"]["lives"] for i in k]) for a in ("random", c))
    D = np.random.default_rng(0).integers(0, len(seeds), (10_000, len(seeds)))
    v = lambda x: ci(np.r_[x.mean(), x[D].mean(1)])  # noqa: E731
    print(f"IS SOMETHING GIVEN TO HIM? {len(seeds)} Bobs, the exam at the end of school, apples a life: " + "   ".join(f"{a} {show(v(x), '.2f')}" for a, x in X.items()))
    void = False
    for a, b in (("newborn", "liar"), ("liar", "newborn")):
        r, o = v(X[a] - X["random"]), v(X[a] - X[b])
        void |= r[1] > 0 and o[1] > 0
        print(f"  {a} minus random moves {show(r)}, minus {b} {show(o)}")
    print("  -> " + ("SOMETHING IS GIVEN: THE TEST IS VOID" if void else "nothing is given"))
    return not void


def main(S, c, rounds):
    t, arms = Table(S), [a for a in S if a != "random"]
    R = rules(t, c, rounds)
    V = verdict(R)
    print(f"{t.n} Bobs. THE RULES for {c.upper()}")
    for k, x in R.items():
        print(f"  {k:66s} {'passed' if V[k] else 'NOT PASSED'}")
        for n, v, f, ok in x:
            print(f"      {n:26s} {show(v, f):28s} {'yes' if ok else 'NO'}")
    who = c if all(V.values()) else "bob stays as he is"
    print(f"WHO BECOMES BOB: {who.upper()}")
    exam, home, world = parts(rounds)
    print(f"MUST BE SAID, whatever the rules say: right after a trip (the four exams), {c.upper()} minus NEW")
    for q, f, bad in (("steps", "+.1f", lambda v: v[2] < 0), ("walls", "+.1f", lambda v: v[1] > 0), ("bites", "+.1f", lambda v: v[1] > 0)):
        v = ci(t(c, q, exam) - t("new", q, exam))
        print(f"  {q:6s} {show(v, f)}" + ("   CLEARLY WORSE THAN NEW: this goes into the findings and into every telling of the result" if bad(v) else ""))
    print("TOLD BESIDE (no rule hangs on it)")
    rows = [("school, lives 31-40, apples", "apples", "school", ".2f"), ("exam at the end of school, apples", "apples", "exam0", ".2f"), ("exam at the end of school, steps", "steps", "exam0", ".1f")]
    rows += [(f"exam after trip {r}, apples", "apples", f"exam{r}", ".2f") for r in range(1, rounds + 1)] + [(f"home {r}, apples", "apples", f"home{r}", ".2f") for r in range(1, rounds + 1)] + [(f"home {r}, steps", "steps", f"home{r}", ".1f") for r in range(1, rounds + 1)]
    rows += [(f"{n}, {q}", q, p, f) for n, p in (("exams after the trips", exam), ("home", home)) for q, f in (("steps", ".1f"), ("apples", ".2f"), ("walls", ".1f"), ("bites", ".1f"))] + [("Button World, % survived", "world", world, ".1f")]
    for name, what, p, f in rows:
        print(f"  {name:36s}" + "  ".join(f"{a.upper()} {show(ci(t(a, what, p)), f)}" for a in arms) + f"   {c.upper()} minus NEW {show(ci(t(c, what, p) - t('new', what, p)), '+' + f)}, minus TODAY {show(ci(t(c, what, p) - t('today', what, p)), '+' + f)}")
    k = lambda a, r: 100 * t(a, "apples", f"exam{r}") / t(a, "apples", "exam0")  # noqa: E731
    print("  share of his own school apples kept after trip 1: " + "  ".join(f"{a.upper()} {show(ci(k(a, 1)), '.1f')}" for a in arms) + f"   {c.upper()} minus NEW {show(ci(k(c, 1) - k('new', 1)), '+.1f')}")
    if "random" in S:
        print("  random moves: " + ", ".join(f"{n} {q} {show(ci(t('random', q, p)), f)}" for n, p in (("exam", "exam0"), ("home", "home")) for q, f in (("steps", ".1f"), ("apples", ".2f"), ("walls", ".1f"), ("bites", ".1f"))))
    return R, who


def gather(out, arms, seeds, rounds, n=6):
    jobs = [(str(Path(out) / f"{a}_{s}.npz"), a, s, rounds) for a in arms for s in seeds]
    missing = [j[0] for j in jobs if not Path(j[0]).exists()]
    assert not missing, f"{len(missing)} lives are missing: no analysis before every Bob is done"
    with ProcessPoolExecutor(n) as ex:
        X = list(ex.map(count, jobs, chunksize=8))
    bad, k = [x for x in X if isinstance(x, str)], len(seeds)
    return {a: X[i * k:(i + 1) * k] for i, a in enumerate(arms)}, bad


if __name__ == "__main__":
    import run_half as H
    if sys.argv[1:2] == ["sound"]:
        S, bad = gather(H.OUT, H.ARMS, H.SEEDS, H.ROUNDS, int(sys.argv[2]))
        twice = H.OUT.with_name("half_test_again")
        bad += [f"trial {x.name}: not 22 boards" for x in (H.trial_path(H.OUT, w, s) for s in H.TRIAL for w in ("newborn", "liar")) if not x.exists() or len(json.loads(x.read_text())) != 22]
        bad += [f"{a} {s}: lived a second time he is not the same" for s in H.lot() for a in H.ARMS if not H.same(H.R.path(H.OUT, a, s), H.R.path(twice, a, s))]
        (H.OUT / "counts.json").write_text(json.dumps({"ok": not bad, "bad": bad, "counts": S}))
        print("THE RECORD IS SOUND" if not bad else f"NOT SOUND, no analysis: {bad[:20]}")
    else:
        J = json.loads((H.OUT / "counts.json").read_text())
        assert J["ok"] and all(len(J["counts"][a]) == len(H.SEEDS) for a in H.ARMS), "first `python analyse_half.py sound 6`; it must say that the record is sound"
        if controls(H.CAND, H.OUT, list(H.TRIAL), J["counts"], list(H.SEEDS)):
            main(J["counts"], H.CAND, H.ROUNDS)
