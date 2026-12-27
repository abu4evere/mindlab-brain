"""Look 65 (design/portable_brain/one_bob_looks_v1.md): where does the hunger of the one Bob in Button World come from? The same rule as "told" in one.py, one thing changed at a time.
  python repair.py run 6 4120 4168 parts=snake            Snake and Button World first
  python repair.py show 4120 4168
  told 5k         he remembers 5,000 moments, as the main Bob, not 20,000
  told small      5,000 moments and 24 numbers: the main Bob and nothing but the rule
  told fresh      what told about his hunger long ago fades (half of it in about 1,400 steps)
  told fresh 5k   that and 5,000 moments
  big long        no rule at all: the main Bob with 36 numbers and 20,000 moments"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import one
from one import N
from portable.studies.quiet_wires import brain


class Fresh(one.Told):
    def volume(self):
        T = super().volume()
        for q in (self.k, self.xx, self.xu):
            q *= 1 - 50 / 2_000                                             # asked every 50 steps
        return T


class Bob(one.Bob):
    def __init__(self, seed, base, fresh=False):
        self.how, self.rule, self.fresh = "told", {}, fresh
        brain.Bob.__init__(self, seed, front="in", parts="soft", **base)

    def attach(self, body):
        i = super().attach(body)
        if self.fresh:
            self.ways[i].__class__ = Fresh
        return i


ARMS = {"told 5k": dict(base=dict(size=(16, 36))), "told small": dict(base={}), "told fresh": dict(base=dict(size=(16, 36), memory=20_000), fresh=True), "told fresh 5k": dict(base=dict(size=(16, 36)), fresh=True), "big long": None}
one.ARMS.update({a: {} for a in ARMS})                                      # so that their lives lie beside the others
was = N.born
N.born = lambda arm, seed: was(arm, seed) if arm not in ARMS else brain.Bob(seed, size=(16, 36), memory=20_000) if arm == "big long" else Bob(seed, **ARMS[arm])

if __name__ == "__main__":
    a = sys.argv[2:]
    parts = next((q[6:].split(",") for q in a if q.startswith("parts=")), list(N.PARTS))
    a = [q for q in a if not q.startswith("parts=")]
    if sys.argv[1] == "run":
        arms = a[3:] or list(ARMS)
        jobs = [(p, q, s) for s in range(int(a[1]), int(a[2])) for q in arms for p in parts if not N.file(p, q, s).exists()]
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one.one, jobs))
        print("ALL DONE", flush=True)
    else:
        S = range(int(a[0]), int(a[1]))
        N.show(S, ["now", "told"] + list(ARMS))
        N.show(S, ["told"] + list(ARMS))
