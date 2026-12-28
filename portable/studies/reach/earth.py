"""What lies in the ground smells of earth too (design/portable_brain/earth_smell_v1.md; the creator's yes, 28 Dec 2026, 18:3x: "Yea why not").
  python earth.py check                    the two smells now differ; without the law it is the old land to the last bit
  python earth.py run workers from to      every land three times: as it is, with earth, random moves
  python earth.py show from to
One law in a copy of the growing land, nothing else: whatever lies in the ground smells half of what lies there and half of earth, by the same rule by which a body smells half of bodies and half of itself. What earth smells like is
thrown by dice for every land, and is the same for all that lies in its ground. Nobody is told what it means. Everybody is today's Bob."""
import json
import sys
import time

import numpy as np
import reach
from concurrent.futures import ProcessPoolExecutor
from reach import DIR, growing, long, slope, More, replace
from portable.worlds.seeds import KINDS, STEPS
from portable.body import Obs

OUT, STEPS_, ARMS = reach.Path(__file__).resolve().parents[2] / "output" / "earth", 12_000, ("as it is", "earth", "random")
OLD_NOSE, OLD_STEP = long.Quick._obs, long.QuickGround.step


def ground_smell(land):
    """What good and bad fruits smell like in the ground, as strong as in the air."""
    if not hasattr(land, "earth"):
        e = np.random.default_rng([land.seed, 9]).random(KINDS)
        p = land.pattern + e / np.linalg.norm(e)
        land.earth = p / np.linalg.norm(p, axis=1, keepdims=True)
    return land.earth


def nose(self):
    """long.Quick's nose, but for what lies in the ground."""
    land, L = self.land, self.land.laws
    if not land.buried:
        return OLD_NOSE(self)
    lies, land.buried = land.buried, {}
    o = OLD_NOSE(self)
    land.buried = lies
    (dr, dc), (r, c), air = STEPS[self.heading], self.at, o.senses[:2 * KINDS].reshape(2, KINDS).copy()
    for side, sg in enumerate((-1, 1)):
        y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
        for p in ((r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
            if p in lies and np.hypot(p[0] - r, p[1] - c) <= L.near:
                air[side] += ground_smell(land)[lies[p][0]] / max(.5, np.hypot(p[0] - y, p[1] - x)) ** L.fall
    return Obs(np.append(air.ravel(), o.senses[2 * KINDS:]), *o[1:])


def file(arm, s):
    return OUT / arm.replace(" ", "_") / f"{s}.json"


def life(job):
    arm, s, steps = job
    if file(arm, s).exists():
        return job, 0
    count = {}                                                              # what lies under him, long enough and with an empty pouch: moments, and how often he uses the pouch move

    def step(self, moves):
        for b, a in zip(self.bodies, moves):
            if b.pouch < 0:
                x = self.buried.get(b.at)
                since = 0 if x is None else self.t - (x[1] - self.laws.keep)
                k = "nothing" if x is None else "fresh" if since < 3 else ("good" if x[0] == self.good else "bad") + (" own" if x[2] == b.k else " other")
                q = count.setdefault(k, [0, 0])
                q[0], q[1] = q[0] + 1, q[1] + (a == 3)
        return OLD_STEP(self, moves)
    long.QuickGround.step, long.Quick._obs, reach.KINDS = step, nose if arm == "earth" else OLD_NOSE, (16, 16)
    r = reach.live("random" if arm == "random" else "mixed", s, steps)
    r["count"] = count
    file(arm, s).parent.mkdir(parents=True, exist_ok=True)
    long.save(file(arm, s), r)
    return job, r["seconds"]


def land_numbers(r):
    c, get = r["count"], lambda *k: np.sum([r["count"].get(x, (0, 0)) for x in k], 0)
    share = lambda q: 100 * q[1] / q[0] if q[0] else np.nan
    good, bad, none = get("good own", "good other"), get("bad own", "bad other"), get("nothing")
    d = {"pouch move, good food under him": share(good), "pouch move, bad food under him": share(bad), "pouch move, nothing under him": share(none), "good minus nothing": share(good) - share(none), "good minus bad": share(good) - share(bad), "moments on good food": good[0]}
    n = reach.numbers(r["lives"])
    return {**d, **{k: v for k, v in n.items() if not k.startswith("where was he") or k == "where was he 100 steps ago, numbers"}}


def show(seeds):
    A = {a: [land_numbers(json.loads(file(a, s).read_text())) for s in seeds if all(file(b, s).exists() for b in ARMS)] for a in ARMS}
    n = len(A["earth"])
    print(f"{n} lands, each lived three times")
    print(f"{'':40s}{'as it is':>9s}{'earth':>9s}{'random':>9s}   earth minus as it is [99 of 100, over lands]   earth minus random")
    pick = np.random.default_rng(0).integers(n, size=(10_000, n))
    for k in A["earth"][0]:
        a, e, z = (np.array([x[k] for x in A[w]], float) for w in ARMS)
        say = ""
        for d in (e - a, e - z):
            lo, hi = np.nanpercentile(np.nanmean(d[pick], 1), [.5, 99.5]) if np.isfinite(d).any() else (np.nan, np.nan)
            say += f"   {np.nanmean(d) if np.isfinite(d).any() else np.nan:+8.2f} [{lo:+.2f}, {hi:+.2f}]{' clear' if lo * hi > 0 else '      '}"
        print(f"{k:40s}{np.nanmean(a):9.2f}{np.nanmean(e):9.2f}{np.nanmean(z) if np.isfinite(z).any() else np.nan:9.2f}{say}")
    e = np.array([x["good minus nothing"] for x in A["earth"]])
    print("in the land with earth, good food under him minus nothing under him:", round(float(np.nanmean(e)), 2), np.nanpercentile(np.nanmean(e[pick], 1), [.5, 99.5]).round(2))


if __name__ == "__main__":
    if sys.argv[1] == "check":
        growing.Mortal = long.Quick
        for law in (OLD_NOSE, nose):
            long.Quick._obs = law
            for what, d in (("ripe fruit right ahead", 1), ("fruit in the ground under him", 0), ("fruit in the ground right ahead", 1)):
                land = long.QuickGround(77, 1, replace(More(), size=slope.SIZE, most=slope.MOST, stones=0))
                land.kind[:], land._near = -1, None
                b = land.bodies[0]
                b.at, b.heading = (30, 30), 1
                if "ripe" in what:
                    land.kind[30, 30 + d], land.wait[30, 30 + d] = land.good, 0
                else:
                    land.buried[30, 30 + d] = (land.good, 3000, 0)
                print("earth" if law is nose else "as it is", f"{what:34s}", np.round(b._obs().senses[:6], 3))
        t, key = time.time(), lambda r: [(x["name"], x["lived"], x["stored"], x["dug"], x["late"], x["hunger"]) for x in r["lives"]]
        long.Quick._obs, reach.KINDS = OLD_NOSE, (16, 16)
        a = reach.live("mixed", 77, 150, read=False)
        life(("as it is", 77, 150))
        b = json.loads(file("as it is", 77).read_text())
        life(("earth", 77, 150))
        c = json.loads(file("earth", 77).read_text())
        print("counting changes nothing:", key(a) == key(json.loads(json.dumps(b))), "| with earth lives differ:", key(b) != key(c), "|", b["count"], "|", round(time.time() - t), "s")
    elif sys.argv[1] == "run":
        t, workers, lo, hi = time.time(), *(int(x) for x in sys.argv[2:5])
        with ProcessPoolExecutor(workers) as ex:
            for n, (job, sec) in enumerate(ex.map(life, [(a, s, STEPS_) for s in range(lo, hi) for a in ARMS]), 1):
                print(f"{time.strftime('%H:%M:%S')} {job[0]} {job[1]}: {sec:.0f} s; {n} of {3 * (hi - lo)}", flush=True)
        print("EARTH DONE")
    else:
        show(range(int(sys.argv[2]), int(sys.argv[3])))
