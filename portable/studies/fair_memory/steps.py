"""The steps in between (design/steps_between_v1.md): eight foods, four good, two rules in turn; the second rule turns over none, a quarter, half, three quarters or all of the first. Nothing else differs.
  python steps.py try | check | run WORKERS"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import fair
import numpy as np
import unseen
import wide  # noqa: F401  (its make_bob knows the wide brain)
from count_mend import measures

OUT, BOBS, SIDE = fair.ROOT / "portable/output/steps_between", range(71_000_216, 71_000_240), 10
A = [0, 1, 2, 3]
TURN = {"none": A, "quarter": [0, 1, 2, 4], "half": [0, 1, 4, 5], "three": [0, 4, 5, 6], "all": [4, 5, 6, 7]}
ARMS = ("today", "wide", "bank", "told")


def throw(x):
    level, bob, side = x
    return dict(world=level, size=side, kinds=8, each=1, rules=[A, TURN[level]], seen=False, plan=[0, 1, 0, 1, 0, 1], ends=np.cumsum(np.random.default_rng([bob, 55]).integers(1500, 2501, 6)).tolist())


class Noted(unseen.AnyFood):
    """The same room; it only writes down which food was eaten."""
    eaten = []

    def step(self, a):
        o = super().step(a)
        if self.ate >= 0:
            Noted.eaten.append(int(self.ate))
        return o


def live(x, arm, bob, steps=None):
    Noted.eaten = []
    r = unseen.live(x, arm, bob, steps)
    assert len(Noted.eaten) == len(r["bites"]) and all((k in r["rules"][r["plan"][p]]) == bool(g) for k, (_, p, g) in zip(Noted.eaten, r["bites"]))
    return dict(r, which=Noted.eaten)


unseen.throw, unseen.AnyFood = throw, Noted


def job(x):
    level, arm, bob = x
    f = OUT / level / arm / f"{bob}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(live((level, bob, SIDE), arm, bob), default=int))
    return x


if __name__ == "__main__":
    if sys.argv[1] == "try":  # is the bigger room as hard as the first one? Bobs 71,900,030 to 032, never counted, only today's Bob, only where nothing changes
        for side in (7, 10):
            R = [unseen.live(("none", b, side), "today", b) for b in (71_900_030, 71_900_031, 71_900_032)]
            print("side", side, [round(measures(r)["survive"]) for r in R], [r["sec"] for r in R], flush=True)
    if sys.argv[1] == "check":  # Bob 71,900,033, never counted: before the first change all levels are one life, after it they part
        R = {v: live((v, 71_900_033, SIDE), "bank", 71_900_033, 3200) for v in TURN}
        e = R["none"]["ends"][0]
        cut = lambda v: [b for b in R[v]["bites"] if b[0] < e]  # noqa: E731
        assert all(cut(v) == cut("none") for v in TURN) and len({json.dumps(R[v]["bites"]) for v in TURN}) == 5
        print("one life until the first change at", e, "and five lives after it")
    if sys.argv[1] == "run":
        todo = [(v, a, b) for b in BOBS for v in TURN for a in ARMS if not (OUT / v / a / f"{b}.json").exists()]
        t0, n = time.time(), 0
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for f in as_completed([ex.submit(job, x) for x in todo]):
                n += 1
                print(time.strftime("%H:%M"), n, "of", len(todo), *f.result(), flush=True)
        print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)
