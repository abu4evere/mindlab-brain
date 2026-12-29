"""Sixth check (29 Dec 2026), the same newborns: can he find in his own life how to take in the smells, instead of getting the logarithm from us? (DeepSeek and Grok would forbid it.)
Uses the copy's own part (studies/picture/adds.py) as it would live in him; here it only looks on (way "watch"), so these Bobs live as they always did.
  python blur6.py land"""
import json
import sys
import time

import inside as I
import numpy as np
from inside import B, Q, copy, truly

sys.path.insert(0, str(B.prey.HERE.parent / "picture"))
import adds as A  # noqa: E402

OUT, FEW, AGES, HOLDS = B.OUT.parent / "bob_blur6", 4, (500, 1_000, 2_000), (1e-4, 1e-3)
looked = []


def asked(ag, land, b):
    if b.k not in looked and len(looked) >= FEW:
        return None
    looked.append(b.k)
    was = {k: copy.copy(getattr(ag, k)) for k in ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")}
    ad, dice, plan, out = ag.adds, ag.rng.bit_generator.state, ag.plan_fn, {}
    ag.learning, last, now = False, ad.last, ad.now

    def mover(way):
        def start(me):
            for k in ("h", "h_slow", "prev_action", "prev_needs"):
                setattr(ag, k, copy.copy(was[k]))
            ad.last = last
            ag.plan_fn = truly(ag, me, 1) if way == "true1" else plan
            return ag.act
        return start
    out["own"] = Q.reach(land, b, mover("own"))
    for ad.taken in ("raw", "felt", "rank", "usual", "curve", "chosen", "log"):
        for ad.hold in HOLDS:
            ad.lay()
            for ad.way in ("alone",):
                out[f"{ad.taken} {ad.hold:g} {ad.way}"] = Q.reach(land, b, mover("adds"))
    ad.way, ad.R, ad.last, ad.now = "watch", None, last, now
    out["true1"] = Q.reach(land, b, mover("true1"))
    ag.plan_fn = plan
    for k, x in was.items():
        setattr(ag, k, x)
    ag.rng.bit_generator.state = dice
    return out


def born(b, seed):
    return A.born(b, seed, "watch")


if __name__ == "__main__":
    s, t0 = int(sys.argv[1]), time.time()
    A.EVERY = 10 ** 9                                                       # laid only when asked
    B.Wild, B.asked, B.AGES, B.born = Q.Still, asked, tuple(a for a in AGES if len(sys.argv) < 3 or a <= int(sys.argv[2])), born
    r = B.live("law", s, int(sys.argv[2]) if len(sys.argv) > 2 else 2_000)
    B.long.save(OUT / f"{s}.json", r)
    print(f"land {s}: {time.time() - t0:.0f} s", [(x["name"], x["lived"], x["good"]) for x in r["lives"][:6]])
