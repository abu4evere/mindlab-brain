"""The four worlds for any Bob of brain.py: the worm's practice worlds (each Bob his own, dial.by_dice), Snake, Button World and the two houses with eyes (as in look44).
  python night.py run 6 4400 4424 now quiet ...      lives that are done are skipped; add parts=worm,stay,snake,eyes to choose
  python night.py show 4400 4424 now quiet ...       everything against the first arm named
  python night.py check                              the switches off = the main Bob, move for move
Parts: worm = home 6,000 steps, exam, 3,000-9,000 steps elsewhere, exam at home and there. stay = his twin who never leaves, the same moments. snake = school, exam, 6,000 steps in Button World, exam. eyes = house A, exam, house B, exams."""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "worm_exam")]
from portable.studies.quiet_wires import brain  # noqa: E402
import look36 as L  # noqa: E402
import look37  # noqa: E402
import look44  # noqa: E402
import worm as W  # noqa: E402
from dial import Dial, by_dice  # noqa: E402

OUT = HERE.parents[1] / "output" / "quiet_wires"
PARTS = ("worm", "stay", "snake", "eyes")
ARMS = {"now": {}, "random": None,
        "in": dict(front="in"), "quiet": dict(front="quiet"), "used in": dict(front="in", parts="used"), "still": dict(front="in", parts="white, then still"),
        "dream": dict(dream=16), "quiet dream": dict(front="quiet", dream=16), "in dream": dict(front="in", dream=16),
        "soft": dict(front="in", parts="soft"), "half": dict(front="in", parts="half"), "fast": dict(step=4.0), "busy": dict(dream=16, every=4), "soft busy": dict(front="in", parts="soft", dream=16, every=4), "soft fast": dict(front="in", parts="soft", step=4.0),
        "beside soft": dict(front="beside", parts="soft"), "beside same": dict(front="beside, same", parts="soft"),
        "middle": dict(front="in", parts="middle"), "used soft": dict(front="in", parts="used soft"), "soft own middle": dict(front="in", parts="soft, own middle"),
        "even 1": dict(front="in", parts="even 1"), "even 3": dict(front="in", parts="even 3"),
        "own lines": dict(front="own lines", parts="soft", size=(32, 24)), "own lines big": dict(front="own lines", parts="soft", size=(32, 36)), "big": dict(size=(16, 36))}
OLB = ARMS["own lines big"]
ARMS.update({"olb 32": dict(OLB, relived=32), "olb 64": dict(OLB, relived=64), "olb dream": dict(OLB, dream=16, run=4), "olb calm": dict(OLB, calm=3_000.0), "olb even 1": dict(OLB, parts="even 1"), "soft big": dict(front="in", parts="soft", size=(16, 36))})
SB = ARMS["soft big"]
ARMS.update({"soft big calm": dict(SB, calm=3_000.0), "soft big 32": dict(SB, relived=32), "soft bigger": dict(SB, size=(16, 48)),
             "soft big fine": dict(SB, floor=1e-4), "soft big long": dict(SB, memory=20_000), "soft big old": dict(SB, old=.75)})
ARMS.update({"soft big know": dict(SB, steady=1_000), "soft big steady": dict(SB, steady=1_000, whole=True), "soft big steady 300": dict(SB, steady=300, whole=True), "soft big two": dict(SB, steady=1_000, whole=True, two=True)})
ARMS["soft big long 32"] = dict(SB, memory=20_000, relived=32)
ARMS["soft big wide"] = dict(front="in", parts="soft", cfg=brain.replace(brain.Config(), d_in=16, d_z=36, hidden=64))
file = lambda part, arm, seed: OUT / arm.replace(" ", "_") / f"{part}_{seed}.json"


def born(arm, seed):
    return None if ARMS[arm] is None else brain.Bob(seed, **ARMS[arm])


class Worm(look37.Life.__bases__[0]):
    def __init__(self, seed, arm, ghost=False):
        self.seed, self.arm, self.k, places = seed, arm, 0, by_dice(seed)[0]
        self.w, self.test = Dial(seed, places, ghost=ghost), Dial(seed, places, ghost=ghost)
        self.dice, self.ag = np.random.default_rng([seed, 99]), born(arm, seed)
        if self.ag:
            self.ag.attach(self.w)
            self.empty = {q: L.copy.deepcopy(getattr(self.ag, q)) for q in L.STATE}


class Other(look44.Bob):
    def __init__(self, seed, arm):
        self.arm, self.dice, self.ag = arm, np.random.default_rng([seed, 99]), born(arm, seed)

    def body(self, World, *a, **k):
        return World(*a, **k), World(*a, **k)

    def attach(self, w):
        if self.ag:
            self.ag.attach(w)

    def exam(self, seed, rooms):                                            # the double has the same body
        return super().exam(seed, rooms)


def one(part, arm, seed):
    t = time.time()
    if part in ("worm", "stay"):
        life, away, ex = Worm(seed, arm), by_dice(seed)[1], {}
        home = life.go(W.HOME, 6_000)[-2_000:]
        if life.ag:
            ex["before"] = life.exam(W.HOME)
            life.go(W.HOME if part == "stay" else W.AWAY, away)
            ex["after"], ex["other place"] = life.exam(W.HOME), life.exam(W.AWAY)
        r = {"home": [1_000 * home[:, 2].mean(), 1_000 * home[:, 3].mean()], "hunger": [100 * home[:, 0].mean(), 1_000 * home[:, 1].mean()], "exams": ex}
    else:
        r = {"snake": look44.snake, "eyes": look44.eyes}[part](Other(seed, arm), seed)
    p = file(part, arm, seed)
    p.with_suffix(".part").write_text(json.dumps({**r, "seconds": time.time() - t}))
    p.with_suffix(".part").replace(p)


bal = lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1))


def numbers(arm, seeds):
    """Every line of the table: name -> (one number for each Bob, which way is good)."""
    J = lambda part: [json.loads(file(part, arm, s).read_text()) for s in seeds] if all(file(part, arm, s).exists() for s in seeds) else None
    out, w, st, sn, ey = {}, J("worm"), J("stay"), J("snake"), J("eyes")
    if w and w[0]["exams"]:
        e = {n: np.array([d["exams"][n] for d in w], float)[..., 0] for n in ("before", "after", "other place")}
        out.update({"nose: home, before he leaves": (bal(e["before"]), 1), "nose: home, after living elsewhere": (bal(e["after"]), 1), "nose: the other place": (bal(e["other place"]), 1),
                    "nose: alone, 30 of 40 before and after": (100.0 * (((e["before"] == 1).sum(1) >= 30) & ((e["after"] == 1).sum(1) >= 30)), 1)})
    if w:
        out["nose: good bites of 1,000 steps"] = (np.array([d["home"][0] for d in w]), 1)
        out["nose: bad bites of 1,000 steps"] = (np.array([d["home"][1] for d in w]), -1)
    if st and st[0]["exams"]:
        out["nose: his twin who stayed"] = (bal(np.array([d["exams"]["after"] for d in st], float)[..., 0]), 1)
    if sn:
        out.update({"Snake: apples a life, after school": (np.array([d["after school"][1] for d in sn]), 1), "Snake: steps a life, after school": (np.array([d["after school"][0] for d in sn]), 1),
                    "Button World: hunger (100 = starving)": (np.array([d["buttons"][0] for d in sn]), -1),
                    "Snake: apples, after Button World": (np.array([d["after Button World"][1] for d in sn]), 1), "Snake: steps, after Button World": (np.array([d["after Button World"][0] for d in sn]), 1)})
    if ey:
        out.update({f"eyes: {n}": (np.array([d[n] for d in ey]), 1) for n in ("house A", "house A, after B", "house B")})
    return out


def show(seeds, arms):
    X = {a: numbers(a, seeds) for a in arms}
    I = np.random.default_rng(0).integers(len(seeds), size=(10_000, len(seeds)))
    names = list(dict.fromkeys(n for a in arms for n in X[a]))
    print(f"{len(seeds)} old Bobs ({seeds[0]}-{seeds[-1]}); in brackets: minus '{arms[0]}', 95% interval; + clearly better, ! clearly worse")
    print(f"{'':42s}" + "".join(f"{a:>31s}" if i else f"{a:>9s}" for i, a in enumerate(arms)))
    for n in names:
        row = f"{n:42s}"
        for i, a in enumerate(arms):
            if n not in X[a]:
                row += f"{'-':>31s}" if i else f"{'-':>9s}"
                continue
            x, good = X[a][n]
            if i == 0 or n not in X[arms[0]]:
                row += f"{x.mean():9.1f}" + ("" if i == 0 else " " * 22)
            else:
                d = x - X[arms[0]][n][0]
                lo, hi = np.percentile(d[I].mean(1), [2.5, 97.5])
                g = lo > 0 if good > 0 else hi < 0
                b = hi < 0 if good > 0 else lo > 0
                row += f"{x.mean():9.1f} ({d.mean():+5.1f} [{lo:+5.1f},{hi:+5.1f}]{'+' if g else '!' if b else ' '})".rjust(31)
        print(row)
    for a in arms:
        if "nose: his twin who stayed" in X[a] and "nose: home, after living elsewhere" in X[a]:
            A, T = X[a]["nose: home, after living elsewhere"][0], X[a]["nose: his twin who stayed"][0]
            q = np.percentile(A[I].mean(1) / T[I].mean(1), [2.5, 97.5])
            print(f"{a}: kept, against his twin {100 * A.mean() / T.mean():.0f}% [{100 * q[0]:.0f}, {100 * q[1]:.0f}]")


def run(workers, seeds, arms, parts):
    jobs, t = [(p, a, s) for s in seeds for a in arms for p in parts if not file(p, a, s).exists() and not (a == "random" and p in ("stay", "eyes"))], time.time()
    for a in arms:
        file("x", a, 0).parent.mkdir(parents=True, exist_ok=True)
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
            f.result()
            if i % 48 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
    print("ALL DONE", f"{(time.time() - t) / 60:.1f} min", flush=True)


def check():
    """The switches off are the main Bob: the saved lives of looks 38 and 44 come again. Then the wires: start at 0, then learn; taken-apart senses are what they should be."""
    import look38
    for s in (4096, 4097):
        OUT.mkdir(parents=True, exist_ok=True)
        for part, old in (("worm", look38.file("worm", s)), ("snake", look44.file("snake", "now", s)), ("eyes", look44.file("eyes", "now", s))):
            file("x", "now", 0).parent.mkdir(parents=True, exist_ok=True)
            one(part, "now", s)
            a, b = json.loads(file(part, "now", s).read_text()), json.loads(old.read_text())
            if part == "worm":
                assert all(a["exams"][n] == b["exams"][n] for n in ("before", "after", "other place")), (part, s)
            else:
                a.pop("seconds")
                assert a == b, (part, s)
    print("switches off: the saved lives of the main Bob, exam by exam (2 Bobs, three parts)")
    from portable.worlds.snake import SnakeWorld
    for arm in ("quiet", "in"):
        w, ag = SnakeWorld(life=600), brain.Bob(5, **ARMS[arm])
        ag.attach(w)
        a = ag.ways[0]
        X, k, o = [], 0, w.reset(0)
        while len(X) < 3_000:
            X.append(np.array(o.senses))
            m = ag.act(o)
            x = w.step(m)
            ag.learn(o, m, x)
            k += x.done
            o = w.reset(k) if x.done else x
            if len(X) == 10:
                assert not a.wires[0].any()
        U = (np.array(X[-2000:]) - a.m) @ a.T.T
        print(arm, "after 3,000 steps: the wires", "%.3f" % np.abs(a.wires[0]).mean(), "| spread of what he feels", U.std(0).round(2)[:6], "| largest share together", "%.2f" % np.abs(np.corrcoef(U[:, U.std(0) > .1].T) - np.eye((U.std(0) > .1).sum())).max())
    w, ag = SnakeWorld(life=600), brain.Bob(5, dream=16, run=4)
    ag.attach(w)
    o, k = w.reset(0), 0
    for _ in range(4_000):
        m = ag.act(o)
        x = w.step(m)
        ag.learn(o, m, x)
        k += x.done
        o = w.reset(k) if x.done else x
    print("dreams: steps relived by the senses part in 4,000 steps", brain.lib().pb_dreamt(ag._c), "(16 stretches of up to 4 steps, 250 times: at most 16,000)")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        parts = next((a[6:].split(",") for a in sys.argv if a.startswith("parts=")), PARTS)
        rest = [a for a in sys.argv[2:] if not a.startswith("parts=")]
        if sys.argv[1] == "run":
            run(int(rest[0]), range(int(rest[1]), int(rest[2])), rest[3:], parts)
        else:
            show(range(int(rest[0]), int(rest[1])), rest[2:])
