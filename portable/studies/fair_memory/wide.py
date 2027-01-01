"""Is a wider single brain better? (design/wider_brain_v1.md) Two things apart: width (every layer twice as wide) and practice (relives three times as much). unseen.py and fair.py are not touched.
  python wide.py check | time | run WORKERS"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import fair
import mend  # noqa: F401  (unseen.live asks it for the two old arms)
import numpy as np
import unseen
from fair import v22
from portable.config import Config
from portable.fast.engine import FastAgent

OUT = fair.ROOT / "portable/output/wider_brain"
WORLDS, SAFE, SAFE_BOBS = range(48, 120), ("buttons", "snake"), range(71_000_192, 71_000_216)
BOB = lambda k: 71_000_072 + k  # noqa: E731  71,000,120 to 191
ARMS, SAFE_ARMS = ("today", "today_more", "wide", "big"), ("today", "wide", "big")


class Wide(v22.BobBankLearner):
    """today's Bob, and only every layer twice as wide; he relives as much as today's Bob."""

    def __init__(self, w, bob):
        super().__init__("today_bob", w, bob)
        self.bank = [FastAgent(Config(**unseen.BIG), np.random.default_rng([bob, 1]))]
        self.bank[0].attach(w)


_old = mend.make_bob


def make_bob(arm, w, bob):
    return Wide(w, bob) if arm == "wide" else unseen.Big(w, bob) if arm == "big" else _old(arm, w, bob)


mend.make_bob = fair.make_bob = make_bob


def job(x):
    world, arm, bob = x
    f = OUT / str(world if isinstance(world, str) else "thrown") / arm / f"{bob if isinstance(world, str) else world}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(fair.live(world, arm, bob) if isinstance(world, str) else unseen.live(world, arm, bob), default=int))
    return x


def todo():
    for i, k in enumerate(WORLDS):
        yield from ((k, a, BOB(k)) for a in ARMS)
        if i % 3 == 0:
            yield from ((w, a, SAFE_BOBS[i // 3]) for w in SAFE for a in SAFE_ARMS)


if __name__ == "__main__":
    if sys.argv[1] == "check":  # world 900, Bob 71,900,022, never counted
        from portable.worlds.two_houses import TwoHouses
        n = {a: make_bob(a, TwoHouses(), 1).bank[0].cfg for a in ARMS}
        assert n["today"] == n["today_more"] == Config() and n["wide"] == n["big"] == Config(**unseen.BIG)
        import old_same
        print("widths are right;", old_same.same())
        T = list(todo())
        assert len(T) == len(set(T)) == 72 * 4 + 24 * 2 * 3 and max(b for _, _, b in T) == 71_000_215 and min(b for _, _, b in T) == 71_000_120
        print(len(T), "lives")
    if sys.argv[1] == "time":
        for a in ARMS:
            r = unseen.live(901, a, 71_900_022, 2500)
            print(a, round(r["sec"] / 2.5, 2), "ms a step")
    if sys.argv[1] == "run":
        T = [x for x in todo() if not (OUT / str(x[0] if isinstance(x[0], str) else "thrown") / x[1] / f"{x[2] if isinstance(x[0], str) else x[0]}.json").exists()]
        t0, n = time.time(), 0
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for f in as_completed([ex.submit(job, x) for x in T]):
                n += 1
                print(time.strftime("%H:%M"), n, "of", len(T), *f.result(), flush=True)
        print("ALL DONE", round((time.time() - t0) / 60), "min", flush=True)
