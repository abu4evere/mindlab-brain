"""The count of the worlds nobody chose (design/unseen_worlds_v1.md), written before the first counted life. One world with its one Bob is one case.  python count_unseen.py"""
import json

import numpy as np
from count_mend import iv, measures

OUT, WORLDS = "D:/mindlab/portable/output/unseen_worlds", range(48)
ARMS = ("today", "today_more", "big", "forgets", "bank", "mended")

if __name__ == "__main__":
    R = {a: [json.load(open(f"{OUT}/{a}/{k}.json")) for k in WORLDS] for a in ARMS}
    M = {a: [measures(r) for r in R[a]] for a in ARMS}
    v = lambda a, k: np.array([m[k] for m in M[a]], float)  # noqa: E731
    for a in ARMS:
        print(f"{a:10}", *(f"{k} {v(a, k).mean():7.2f}" for k in ("survive", "starved", "lives", "back", "food", "brains")))

    def above(k, a, b, q=99, limit=0.0):
        d = v(a, k) - v(b, k)
        lo, hi = iv(d, q)
        print(f"   {k:7} {a} - {b}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] {'yes' if lo > limit else 'no'} | better in {int((d > 0).sum())} worlds, worse in {int((d < 0).sum())}, same in {int((d == 0).sum())}")
        return lo > limit
    say = lambda name, l: print(f"{name}: {'YES' if all(l) else 'NO'} ({sum(l)} of {len(l)})")  # noqa: E731
    for name, b in (("N1", "today"), ("N2", "today_more"), ("N3", "big"), ("N4", "forgets")):
        say(name, [above(k, "bank", b) for k in ("survive", "back")])
    say("N5", [above(k, "mended", "bank", 90, -5.0) for k in ("survive", "back")])
    print("beside, no line")
    for b in ("today", "today_more", "big", "forgets"):
        [above(k, "mended", b) for k in ("survive", "back")]
    for a, b in (("big", "today"), ("big", "today_more"), ("today_more", "today")):
        [above(k, a, b) for k in ("survive", "back")]
    for name, f in (("parts under 2,000", lambda r: r["ends"][-1] / len(r["ends"]) < 2000), ("parts of 2,000 on", lambda r: r["ends"][-1] / len(r["ends"]) >= 2000), ("walls tell", lambda r: r["seen"]), ("walls tell nothing", lambda r: not r["seen"]), ("2 rules", lambda r: len(r["rules"]) == 2), ("3 rules", lambda r: len(r["rules"]) == 3), ("4 or 5 rules", lambda r: len(r["rules"]) > 3)):
        i = [k for k in WORLDS if f(R["bank"][k])]
        print(f"   {name:19} {len(i):2} worlds:", *(f"{a} {v(a, 'survive')[i].mean():.0f}/{v(a, 'back')[i].mean():.0f}" for a in ARMS), "(survive/back)")
