"""The mend for false signs where the eyes are poor (design/memory_outside_v7.md): six ways to judge a day, tried on the practice net only.
  EYES=self python calm.py try 900     EYES=blind python calm.py try 900
  mind    nearness in what the net itself has come to make of the pictures while learning their names
  hear80  the last 80 moments are asked, not 40
  calm    a day changes its verdict only when it is clearly beyond the bar (a tenth of the way)"""
import sys

import cifar as C
import rivals as R
from concurrent.futures import ProcessPoolExecutor

HOW = {"plain": {}, "mind": dict(MIND=True), "hear80": dict(HEAR=80), "calm": dict(CALM=.1), "mind+calm": dict(MIND=True, CALM=.1), "mind+hear80": dict(MIND=True, HEAR=80), "mind+hear80+calm": dict(MIND=True, HEAR=80, CALM=.1)}
HOME = R.OUT


def one(job):
    how, *rest = job
    R.MIND, R.HEAR, R.CALM, R.STEADY, R.ALSO, R.EXTRA, R.NAMES, R.EVEN = False, 40, 0., 0, None, 100, False, False
    for k, v in HOW[how].items():
        setattr(R, k, v)
    R.OUT = HOME if how == "plain" else HOME.parent / f"{HOME.name}_{how}"
    if how != "plain":
        R.OUT.mkdir(parents=True, exist_ok=True)
        try:
            (R.OUT / f"seen_{rest[2]}.npz").symlink_to(HOME / f"seen_{rest[2]}.npz")
        except FileExistsError:                                             # another worker was quicker
            pass
    return how, C.one(tuple(rest))


if __name__ == "__main__":
    if sys.argv[1] == "same":                                               # the changed program lives the old lives
        import json
        old = json.loads(R.file("turned", "catch", 0).read_text())
        R.OUT = HOME.parent / f"{HOME.name}_same"
        R.OUT.mkdir(exist_ok=True)
        if not (R.OUT / "seen_0.npz").exists():
            (R.OUT / "seen_0.npz").symlink_to(HOME / "seen_0.npz")
        C.one(("turned", "catch", 0))
        new = json.loads(R.file("turned", "catch", 0).read_text())
        print("same lives:", old["right"] == new["right"] and old["caught"] == new["caught"])
    else:
        with ProcessPoolExecutor(4) as ex:
            for how, r in ex.map(one, [(h, w, "catch", int(sys.argv[2])) for h in HOW for w in R.WORLDS]):
                (world, _, _), sec, ends, caught, _, p = r
                near = [min([c - e for c in caught if c >= e] or [9999]) for e in ends[:-1]]
                print(f"{how:18s}{world:8s} whole {p[0]:5.1f}  back {p[1]:5.1f}  first {p[2]:5.1f}  end of stay {p[4]:5.1f}   signs {len(caught):3d} for {len(ends) - 1}, seen after {near}   {sec} s", flush=True)
