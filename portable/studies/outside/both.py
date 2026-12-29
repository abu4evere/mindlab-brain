"""Two that foresee, and who foresaw better lately speaks louder (design/memory_outside_v15.md). EYES= | self | blind
  python both.py same          being looked at changes nothing: both live their old lives to the last bit
  python both.py try 4         practice: eyes 900, dice 920 to 923
  python both.py run 4 H       the race: eyes 0 to 7, dice 400 to 407
  python both.py show H
  python both.py twice 4 H     asked after the race: against two nets that both live by the recipe
A life leaves `told/<world>/<way>_<seed>.npz`: how likely the net held the true answer of every new moment before it learned it, and at every asking what it says of the 500 photos (likelihoods). Out of these two files everything here is reckoned."""
import json
import sys

import calm
import known
import numpy as np
import rivals as R
from concurrent.futures import ProcessPoolExecutor

W, NAMES, HALF, LEAST = R.WORLDS, ("whole time", "back in a known world", "back, first 30 steps", "in a new world", "end of every stay"), (5, 10, 20, 40, 80), .01
PAIR, SEEDS = ("long", "recent20"), range(400, 408)
base = lambda how: calm.HOME.parent / f"{calm.HOME.name}_{how}"
told = lambda way, w, s: base("told") / w / f"{way}_{s}.npz"


def likely(net, x):
    s = net.sees(x) @ net.P[2] + net.P[3]
    p = np.exp(s - s.max(1, keepdims=True))
    return p / p.sum(1, keepdims=True)


def one(job):
    way, w, s, again = job
    p = told(way, w, s)
    if p.exists():
        return job
    heard, asked, truth = [], [], []

    def tell(t, net, X, name, x1, y1):
        heard.append(likely(net, x1)[np.arange(len(y1)), y1])
        if X is not None:
            asked.append(likely(net, X).astype(np.float32))
            truth.append(name)
    R.TELL = tell
    try:
        if way in ("long", "longtwin"):
            how, R.TWIN = f"told_{way}", way == "longtwin"
            calm.HOW[how] = dict(MIND=True, EXTRA=300)
            old = base(how) / w / "catch" / f"{s}.json"
            if again and old.exists():
                old.unlink()                                                # only this program's own file
            calm.one((how, w, "catch", s))
            r = json.loads(old.read_text())
        else:
            r = known.life(w, way, s, json.loads((base("told_long") / w / "catch" / f"{s}.json").read_text())["caught"])
    finally:
        R.TELL, R.TWIN = None, False
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p, heard=np.array(heard), asked=np.array(asked), truth=np.array(truth), right=np.array(r["right"]), ends=np.array(r["ends"]))
    return job


def numbers(right, ends, w):
    """As rivals.parts."""
    r, e, plan = np.asarray(right), [0] + [v // R.LOOK for v in ends], R.PLAN[w]
    back, new = ([p for p in range(1, len(plan)) if (plan[p] in plan[:p]) == b] for b in (True, False))
    f = lambda P, a, b: np.mean([r[e[p] + a:e[p] + b].mean() for p in P])
    return [r[e[1]:].mean(), f(back, 1, 11), f(back, 1, 4), f(new, 1, 11), np.mean([r[e[p + 1] - 10:e[p + 1]].mean() for p in range(1, len(plan))])]


def louder(heard, half):
    """The weight of the second net before each step (rows: steps, two moments each)."""
    fade, x, out = .5 ** (heard[0].shape[1] / half), 0., []
    d = (np.log(np.maximum(heard[1], LEAST)) - np.log(np.maximum(heard[0], LEAST))).sum(1)
    for v in d:
        out.append(1 / (1 + np.exp(-np.clip(x, -50, 50))))
        x = fade * x + v
    return np.array(out)


def ways(w, s, halves=HALF):
    a, b = (np.load(told(k, w, s)) for k in PAIR)
    assert (a["truth"] == b["truth"]).all() and (a["ends"] == b["ends"]).all()
    A, B, T, ends = a["asked"], b["asked"], a["truth"], a["ends"]
    right = lambda P: 100 * (P.argmax(2) == T).mean(1)
    out = {PAIR[0]: a["right"], PAIR[1]: b["right"], "evenly": right(A + B), "the better one, known": np.maximum(a["right"], b["right"])}
    for h in halves:
        q = louder((a["heard"], b["heard"]), h)[::R.LOOK][:, None, None]
        out[f"H {h}"] = right((1 - q) * A + q * B)
    return {k: numbers(v, ends, w) for k, v in out.items()}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "same":
        for w in W:
            one(("long", w, 920, True)), one(("recent20", w, 920, True))
            for way, p in (("long", base("long") / w / "catch" / "920.json"), ("recent20", base("known") / w / "recent20" / "920.json")):
                z = np.load(told(way, w, 920))
                print(calm.HOME.name, w, way, "the old life:", z["right"].tolist() == json.loads(p.read_text())["right"], "| its likelihoods say the same:", np.allclose(np.round(100 * (z["asked"].argmax(2) == z["truth"]).mean(1), 2), z["right"], atol=.011), flush=True)
    elif a[0] in ("try", "run"):
        seeds = range(920, 924) if a[0] == "try" else SEEDS
        for s in seeds:
            f = calm.HOME / f"seen_{s}.npz"
            if a[0] == "run" and not f.exists():
                f.symlink_to(calm.HOME / f"seen_{s - 400}.npz")
        with ProcessPoolExecutor(int(a[1])) as ex:
            for way in PAIR:
                list(ex.map(one, [(way, w, s, False) for s in seeds for w in W]))
        if a[0] == "try":
            for w in W:
                X = [ways(w, s) for s in seeds]
                for k in X[0]:
                    print(f"{calm.HOME.name:20s}{w:8s}{k:24s}" + "  ".join(f"{n} {np.mean([x[k][i] for x in X]):.1f}" for i, n in enumerate(NAMES)), flush=True)
        print("BOTH DONE", flush=True)
    if a[0] == "twice":
        with ProcessPoolExecutor(int(a[1])) as ex:
            list(ex.map(one, [("longtwin", w, s, False) for s in SEEDS for w in W]))
        n, h, ok = len(SEEDS), int(a[2]), {}
        pick = np.random.default_rng(0).integers(n, size=(10_000, n))
        for w in W:
            X, Y, Z = [ways(w, s, (h,)) for s in SEEDS], [], []
            for s in SEEDS:
                p, q = (np.load(told(k, w, s)) for k in ("long", "longtwin"))
                assert (p["truth"] == q["truth"]).all()
                Y.append(numbers(100 * ((p["asked"] + q["asked"]).argmax(2) == p["truth"]).mean(1), p["ends"], w))
                Z.append(numbers(q["right"], p["ends"], w))
            print(f"\n{calm.HOME.name}, {w}, {n} nets: long | its twin alone | long twice | H {h}")
            for i, name in enumerate(NAMES):
                v = [np.array([x["long"][i] for x in X]), np.array(Z)[:, i], np.array(Y)[:, i], np.array([x[f"H {h}"][i] for x in X])]
                d = v[3] - v[2]
                lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5])
                ok[w, i] = lo > 0
                print(f"  {name:24s}" + " ".join(f"{x.mean():6.1f}" for x in v) + f"   together minus long twice {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]{' CLEAR' if lo > 0 else ' WORSE' if hi < 0 else ''}")
        print("  more than having two nets, whole time:", all(ok[w, 0] for w in W), "| in a new world:", all(ok[w, 3] for w in W))
        print("TWICE DONE", flush=True)
    if a[0] in ("run", "show"):
        h = int(a[2] if a[0] == "run" else a[1])
        n, me, rows = len(SEEDS), f"H {h}", {}
        pick = np.random.default_rng(0).integers(n, size=(10_000, n))
        for w in W:
            X = [ways(w, s, (h,)) for s in SEEDS]
            V = {k: np.array([x[k] for x in X]) for k in X[0]}
            print(f"\n{calm.HOME.name}, {w}, {n} nets: " + " | ".join(V))
            for i, name in enumerate(NAMES):
                print(f"  {name:24s}" + " ".join(f"{v[:, i].mean():6.1f}" for v in V.values()), end="   ")
                for k in (*PAIR, "evenly"):
                    d = V[me][:, i] - V[k][:, i]
                    lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5])
                    rows[w, i, k] = 1 if lo > 0 else -1 if hi < 0 else 0
                    print(f"minus {k} {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]{' CLEAR' if lo > 0 else ' WORSE' if hi < 0 else ''}", end="  ")
                print()
        print("  both strengths:", all(rows[w, 3, "long"] == rows[w, 1, "recent20"] == rows[w, 0, "long"] == rows[w, 0, "recent20"] == 1 for w in W), "| the choosing helps:", all(rows[w, 0, "evenly"] == 1 for w in W), "| costs nothing where the old comes back:", all(rows[w, 1, "long"] >= 0 for w in W))
