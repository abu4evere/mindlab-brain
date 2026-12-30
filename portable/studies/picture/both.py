"""The third world of worlds_v1.md: the land of smells once more, 48 new lands (1050 to 1097), each lived once by own, both and alone, 12 first ones of one kind, the same brains at birth. Everything else as in picture.py.
  python both.py run workers 1050 1098        python both.py show 1050 1098        python both.py try land steps"""
import json
import sys
import time

import numpy as np

import everywhere as W
import picture as P
from concurrent.futures import ProcessPoolExecutor, as_completed

OUT, ARMS = P.OUT.parent / "picture_both", ("own", "both", "alone")
file = lambda arm, s: OUT / arm / f"{s}.json"
P.newborn = lambda kind, seed: W.born(P.FIRST_PARENT, seed, {"own": "own", "both": "with", "alone": "alone"}[kind])


def one(arm, s, steps=P.LIVE):
    r = P.live(arm, s, steps)
    P.long.save(file(arm, s), r)
    return arm, s, r


def show(seeds):
    R = {a: {s: json.loads(file(a, s).read_text()) for s in seeds if file(a, s).exists()} for a in ARMS}
    S = [s for s in seeds if all(s in R[a] for a in ARMS)]
    print(f"{len(S)} lands; alive at the end, a land: " + ", ".join(f"{a} {np.mean([R[a][s]['alive'] for s in S]):.2f}" for a in ARMS) + f"\n{'first ones only':50s}" + "".join(f"{a:>9s}" for a in ARMS) + "    both minus own | both minus alone")
    for part in (P.YES, P.MORE):
        for name, f in part.items():
            V = {a: P.drawn([np.sum([f(x) for x in R[a][s]["lives"] if x["parent"] < 0], 0) for s in S]) for a in ARMS}
            print(f"{name:50s}" + "".join(f"{V[a][0]:9.1f}" for a in ARMS) + "  " + P.say(V["both"] - V["own"]) + " | " + P.say(V["both"] - V["alone"]))
        print()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "try":
        for arm in ARMS:
            r = one(arm, int(a[1]), int(a[2]))[2]
            print(arm, f"{r['seconds']:.0f} s", r["alive"], len(r["lives"]), flush=True)
    elif a[0] == "run":
        jobs, t = [(w, s) for s in range(int(a[2]), int(a[3])) for w in ARMS if not file(w, s).exists()], time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                w, s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {s}: {r['alive']} alive at step {r['end']}, {r['seconds']:.0f} s; {i} of {len(jobs)}, about {(time.time() - t) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("BOTH DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
