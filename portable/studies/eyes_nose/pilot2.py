"""Second look at eyes + nose, on the same 32 spare Bobs (1800-1831). What the first look and why_nose.py say: a hand-written follower gains a lot from the nose in fog (13.1 -> 19.5
apples), Bob gains nothing. Which side smells stronger is the quietest thing his body tells him (variance 0.005; the wall numbers 0.054), his senses part is taught to guess the next raw
numbers, all with the same weight, and after 100 lives his inner state carries LESS of it (35%) than that of a Bob who never learned (49%). My guess: learning drops what is quiet.
Two general ways to hear quiet things, on every number of every body, told nothing about noses. Here they sit between body and brain (in the real thing: in the input part each body has):
  gain   every number minus its usual value, divided by its usual spread (nerves do this: they turn themselves up when little is coming in)
  white  the same, and what several numbers say together is said only once, so that the difference between them is as loud as the sum (the eye's first nerve cells do something like it)
Both are worked out from his own life only (usual = everything so far, starting from a spread of 0.05 worth 100 steps), and limited to +-5.
Bodies: fog (eyes reach 2), fog+two, fog+two ghost, dark+two, dark+two ghost; plus dark+two ghost as he is today, which was missing.
THE RULE, before any run: the nose counts as used if fog+two minus fog+two ghost has its 95% interval above 0. A way of hearing is proposed for a plan only if that holds AND a Bob without a
nose does not pay for it (fog with it minus fog today: lower end above -25% of today's apples). If both ways pass, gain (simpler), unless white beats it with an interval above 0. If neither passes,
no big test of eyes + nose is proposed.
python pilot2.py same ; python pilot2.py 6 32 ; python pilot2.py 0 32 only prints"""
import pilot as p  # first: it sets the threads
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

BODIES = {"fog": (2, "none", 0), "fog+two": (2, "two", 0), "fog+two ghost": (2, "two", 1), "dark+two": (0, "two", 0), "dark+two ghost": (0, "two", 1)}
WAY = {f"{b} {h}": h for h in ("gain", "white") for b in BODIES} | {"dark+two ghost": "raw"}
ARMS = {a: BODIES[a.removesuffix(" gain").removesuffix(" white")] for a in WAY}


class Hearing(p.EyesNoseSnake):
    """The same body; its numbers are made equally loud before the brain gets them."""
    way = "raw"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        n = self.n_senses
        self.n, self.m, self.C, self.seen = 0, np.zeros(n), np.zeros((n, n)), 0
        self.W, self.mid = np.eye(n), np.zeros(n)

    def reset(self, seed):
        return self.hear(super().reset(seed))

    def step(self, a):
        return self.hear(super().step(a))

    def hear(self, o):  # once per moment he lives
        if self.way == "raw":
            return o
        s = o.senses
        self.n += 1
        d = s - self.m
        self.m += d / self.n
        self.C += np.outer(d, s - self.m)
        cov = (self.C + 100 * 0.05 * np.eye(len(s))) / (self.n + 100)
        if self.way == "gain":
            z = (s - self.m) / np.sqrt(np.diag(cov))
        else:
            if self.n >= self.seen:  # the turning is worked out again after 1, 2, 4 ... steps, then every 500: it moves slowly
                lam, U = np.linalg.eigh(cov)
                self.W, self.seen = (U / np.sqrt(lam + 1e-3)) @ U.T, self.n + min(max(self.n, 1), 500)
            z = self.W @ (s - self.m)
        return p.Obs(senses=np.clip(z, -5.0, 5.0), needs=o.needs, done=o.done)


def one(job):
    arm, seed = job
    p.ARMS[arm] = ARMS[arm]
    p.EyesNoseSnake, Hearing.way = Hearing, WAY[arm]
    return p.one((arm, seed))


def show(n):
    names = list(ARMS) + ["fog", "fog+two", "fog+two ghost", "dark+two", "random"]
    R = {a: {s: json.load(open(q))["lives"] for s in p.SEEDS[:n] if (q := p.OUT / f"{a}_{s}.json").exists()} for a in names}
    S = sorted(set.intersection(*(set(x) for x in R.values())))
    if not S:
        return print("no Bob has finished every body yet", {a: len(x) for a, x in R.items()})
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    q = lambda v: np.percentile(v[D].mean(1), [2.5, 97.5])  # noqa: E731
    ci = lambda v: "%+.2f [%+.2f, %+.2f]" % (v.mean(), *q(v))  # noqa: E731
    ap = {a: np.array([np.mean([x[1] for x in R[a][s][p.FROM:]]) for s in S]) for a in names}
    T = {a: np.array([np.sum([x[3] for x in R[a][s][p.FROM:]], 0) for s in S]) for a in names}
    pull = {a: 100 * (t[:, 0, 1] - t[:, 0, 2]) / np.maximum(t[:, 0, 0], 1) for a, t in T.items()}
    print(f"{len(S)} Bobs, lives {p.FROM + 1}-{p.LIVES}; 95% intervals over Bobs")
    for a in names:
        L = [x for s in S for x in R[a][s][p.FROM:]]
        d = [x[2] for x in L]
        print(f"  {a:20s} apples {ap[a].mean():5.2f} | steps {np.mean([x[0] for x in L]):4.0f} | " + ", ".join(f"{k} {100 * d.count(k) / len(d):.0f}%" for k in ("wall", "self", "starved", "survived")) + f" | nearer moves with no apple seen {ci(pull[a])}")
    pairs = [(f"{b}{h}", f"{b} ghost{h}") for h in ("", " gain", " white") for b in ("fog+two", "dark+two")] + [(f"{b} {h}", b) for h in ("gain", "white") for b in ("fog", "fog+two", "dark+two")] + [(f"fog+two {h}", f"fog {h}") for h in ("gain", "white")] + [("fog+two white", "fog+two gain")]
    for a, z in pairs:
        v = ap[a] - ap[z]
        print(f"  {a:15s} minus {z:22s} {ci(v)}  ({(v > 0).sum()} up, {(v < 0).sum()} down) | nearer moves {ci(pull[a] - pull[z])}")
    if len(S) == 32:
        ok = {h: q(ap[f"fog+two {h}"] - ap[f"fog+two ghost {h}"])[0] > 0 and q(ap[f"fog {h}"] - ap["fog"])[0] > -0.25 * ap["fog"].mean() for h in ("gain", "white")}
        best = "white" if ok["white"] and (not ok["gain"] or q(ap["fog+two white"] - ap["fog+two gain"])[0] > 0) else "gain" if ok["gain"] else None
        print("RULE:", ok, "->", f"{best} is proposed" if best else "neither is proposed; no big test of eyes + nose")


if __name__ == "__main__":
    if sys.argv[1] == "same":  # with nothing turned up, the wrapped body is the body of the first look; and both ways do what they say
        import pathlib
        import tempfile
        real, p.OUT = p.OUT, pathlib.Path(tempfile.mkdtemp())
        p.LIVES, WAY["fog+two"], ARMS["fog+two"] = 25, "raw", BODIES["fog+two"]
        one(("fog+two", 1800))
        a, b = json.load(open(p.OUT / "fog+two_1800.json"))["lives"], json.load(open(real / "fog+two_1800.json"))["lives"][:25]
        print("nothing turned up = the first look, 25 lives:", [x[:3] for x in a] == [x[:3] for x in b])
        for way in ("gain", "white"):
            w, g, X, Y = Hearing(2, "two", False), np.random.default_rng(0), [], []
            w.way, k = way, 0
            o = w.reset(0)
            for t in range(9000):
                if o.done:
                    k += 1
                    o = w.reset(k)
                else:
                    o = w.step(int(g.integers(3)))
                if t > 4000:
                    X.append(o.senses)
                    Y.append(o.senses[24] - o.senses[25])
            X = np.array(X)
            live = X.std(0) > 1e-6
            print(way, "spread of each number that moves:", f"{X[:, live].std(0).min():.2f} to {X[:, live].std(0).max():.2f}", "| left minus right:", round(float(np.std(Y)), 2), "| largest correlation between two numbers:", round(float(np.abs(np.corrcoef(X[:, live].T) - np.eye(live.sum())).max()), 2))
        sys.exit()
    n = int(sys.argv[2])
    if int(sys.argv[1]):
        with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(one, (a, s)) for s in p.SEEDS[:n] for a in ARMS if not (p.OUT / f"{a}_{s}.json").exists()]):
                f.result()
    show(n)
