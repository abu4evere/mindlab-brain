"""The analysis of the real test of the draft design/portable_brain/half_draft_v1.md. To be locked and committed before any new Bob is born.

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

KEEP, WALLS, WORLD = -0.5, 14.0, -5.0      # apples a life; crashes per 1,000 chances; points of lives survived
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
        """apples a life; walls or bites per 1,000 chances; lives survived in %."""
        parts = [parts] if isinstance(parts, str) else parts
        top, low, k = {"apples": ("apples", "lives", 1), "walls": ("walls", "wall_ch", 1000), "bites": ("bites", "bite_ch", 1000), "world": ("survived", "lives", 100)}[what]
        with np.errstate(all="ignore"):
            return k * self.total(arm, parts, top) / self.total(arm, parts, low)


def ci(x):
    return float(x[0]), *(float(v) for v in np.quantile(x[1:], [.025, .975]))


def show(v, f="+.2f"):
    return f"{v[0]:{f}} [{v[1]:{f}}, {v[2]:{f}}]"


def rules(t, c, rounds):
    """The eight rules for the candidate c."""
    exam, home, world = ([f"{q}{r}" for r in range(1, rounds + 1)] for q in ("exam", "home", "world"))
    d = lambda b, what, parts: ci(t(c, what, parts) - t(b, what, parts))  # noqa: E731
    a = {"1 learns faster than NEW (school lives 31-40, apples)": (d("new", "apples", "school"), "+.2f", lambda v: v[1] > 0),
         "2 keeps no clearly less than NEW (exams after the trips, apples)": (d("new", "apples", exam), "+.2f", lambda v: v[1] > KEEP),
         "3 eats more than NEW at home (apples)": (d("new", "apples", home), "+.2f", lambda v: v[1] > 0),
         "4 forgets less than TODAY (exams after the trips, apples)": (d("today", "apples", exam), "+.2f", lambda v: v[1] > 0),
         "5 eats more than TODAY at home (apples)": (d("today", "apples", home), "+.2f", lambda v: v[1] > 0),
         "6 not bought with walls (after the trips, minus TODAY)": (d("today", "walls", exam), "+.1f", lambda v: v[0] <= 0 and v[2] < WALLS),
         "7 not bought with bites (after the trips, minus TODAY)": (d("today", "bites", exam), "+.1f", lambda v: v[0] <= 0 and v[2] < WALLS),
         "8 a small price in Button World (points survived, minus TODAY)": (d("today", "world", world), "+.1f", lambda v: v[1] > WORLD)}
    return {k: (v, f, bool(ok(v))) for k, (v, f, ok) in a.items()}


def main(S, c, rounds):
    t, arms = Table(S), [a for a in S if a != "random"]
    R = rules(t, c, rounds)
    print(f"{t.n} Bobs. THE RULES for {c.upper()}")
    for k, (v, f, ok) in R.items():
        print(f"  {k:66s} {show(v, f):28s} {'passed' if ok else 'NOT PASSED'}")
    who = c if all(x[2] for x in R.values()) else "new"
    print(f"WHO BECOMES BOB: {who.upper()}")
    exam, home, world = ([f"{q}{r}" for r in range(1, rounds + 1)] for q in ("exam", "home", "world"))
    print("TOLD BESIDE (no rule hangs on it)")
    for name, what, parts, f in [("school, lives 31-40, apples", "apples", "school", ".2f"), ("exam at the end of school, apples", "apples", "exam0", ".2f")] + [(f"exam after trip {r}, apples", "apples", f"exam{r}", ".2f") for r in range(1, rounds + 1)] + \
            [(f"home {r}, apples", "apples", f"home{r}", ".2f") for r in range(1, rounds + 1)] + [("exams after the trips, apples", "apples", exam, ".2f"), ("home, apples", "apples", home, ".2f"), ("walls after the trips", "walls", exam, ".1f"), ("bites after the trips", "bites", exam, ".1f"), ("Button World, % survived", "world", world, ".1f")]:
        print(f"  {name:36s}" + "  ".join(f"{a.upper()} {show(ci(t(a, what, parts)), f)}" for a in arms) + f"   {c.upper()} minus NEW {show(ci(t(c, what, parts) - t('new', what, parts)), '+' + f)}")
    k = lambda a, r: 100 * t(a, "apples", f"exam{r}") / t(a, "apples", "exam0")  # noqa: E731
    print("  share of his own school apples kept after trip 1: " + "  ".join(f"{a.upper()} {show(ci(k(a, 1)), '.1f')}" for a in arms) + f"   {c.upper()} minus NEW {show(ci(k(c, 1) - k('new', 1)), '+.1f')}")
    print("  random moves, apples: exam " + show(ci(t("random", "apples", "exam0")), ".2f") + ", home " + show(ci(t("random", "apples", "home")), ".2f"))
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
        bad += [f"{a} {s}: lived a second time he is not the same" for s in H.lot() for a in H.ARMS if not H.same(H.R.path(H.OUT, a, s), H.R.path(twice, a, s))]
        (H.OUT / "counts.json").write_text(json.dumps({"ok": not bad, "bad": bad, "counts": S}))
        print("THE RECORD IS SOUND" if not bad else f"NOT SOUND, no analysis: {bad[:20]}")
    else:
        J = json.loads((H.OUT / "counts.json").read_text())
        assert J["ok"] and all(len(J["counts"][a]) == len(H.SEEDS) for a in H.ARMS), "first `python analyse_half.py sound 6`; it must say that the record is sound"
        main(J["counts"], H.CAND, H.ROUNDS)
