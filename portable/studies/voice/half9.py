"""The half `call` in its second and last form: scenes of 9 steps instead of 12, new practice Bobs (64,000,100 to 64,000,123), and what counts is whether he calls within his first two steps. (design/portable_brain/voice_v1.md, second part) Everything else is half.py.
  python half9.py check        python half9.py run workers        python half9.py show        python half9.py second"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import half as V
import numpy as np

V.S.LONG["call"], V.EARLY, V.BOBS, V.OUT = 9, 2, range(64_000_100, 64_000_124), V.OUT.parent / "voice9"
LATE, DICE = (8_000, 10_000), 100 * (1 - .75 ** 2)


def job(*j):
    return V.job(*j)


def show():
    import look_half as L
    N = [i for i in V.BOBS if all(V.file("copy", "call", w, i).exists() for w in V.WAYS)]
    R = {w: [json.loads(V.file("copy", "call", w, i).read_text()) for i in N] for w in V.WAYS}
    # of 6 tries at each hunger: [calls in 24 steps, tries in which he called within two steps]
    soon = lambda w, pose, when=LATE: np.array([100 / 6 * np.mean([[x[1] for x in e[pose]] for t, e in r["exams"] if t in when]) for r in R[w]])
    calls = lambda w, pose, when=LATE: np.array([100 / 24 * np.mean([[x[0] for x in e[pose]] for t, e in r["exams"] if t in when]) for r in R[w]])
    me = soon("now", "closed")
    print(f"{len(N)} practice Bobs. Of 100 tries: he calls within his first two steps, beside a closed fruit, the other far: {me.mean():.0f} (dice {DICE:.0f})")
    ok = []
    for name, v in (("C1 more than who got the same visits, called or not", me - soon("other", "closed")), ("C2 more than whose calls bring nobody", me - soon("never", "closed")), ("C3 more than when the other is already there", me - soon("now", "beside")), ("C4 more than at a ripe fruit", me - soon("now", "ripe")), ("C5 more than dice", me - DICE)):
        ok.append(L.over(v))
        print(f"  {name:52s} {L.say(v)}  {'YES' if ok[-1] else 'no'}")
    print("  =>", "HE LEARNED TO CALL WHEN HE NEEDS ANOTHER" if all(ok) else "not shown that he learned to call")
    for w in V.WAYS:
        print(f"     told: {w:5s} within two steps, newborn {soon(w, 'closed', (2,)).mean():.0f}; " + ", ".join(f"{p} {soon(w, p).mean():.0f}" for p in V.POSES["call"]) + "; calls of 100 steps " + ", ".join(f"{p} {calls(w, p).mean():.0f}" for p in V.POSES["call"]))
        T = np.nanmean(np.array([[[np.nan if x is None else x for x in q] for q in r["life"]] for r in R[w]]), 0)
        print(f"        in his life, closed fruit: eats, by 1,000 steps {T[:, 1].round().astype(int).tolist()}, ripe {T[:, 2].round().astype(int).tolist()}; calls in a scene at the end {T[-1, 5] / 100:.1f} and {T[-1, 6] / 100:.1f}; bodies {np.mean([r['bodies'] for r in R[w]]):.0f}")


def second():
    """From the raw files and the plan's words, nothing of show(): signs turned by dice, 20,000 throws, one-sided .025."""
    import random
    d = random.Random(9)
    read = lambda w, pose: {p.stem: sum(row[1] for t, e in json.loads(p.read_text())["exams"] if t in (8000, 10000) for row in e[pose]) * 100 / 36 for p in (V.OUT / "copy" / "call" / w).glob("*.json")}
    me = read("now", "closed")
    for name, x in (("C1 other", read("other", "closed")), ("C2 never", read("never", "closed")), ("C3 beside", read("now", "beside")), ("C4 ripe", read("now", "ripe")), ("C5 dice", dict.fromkeys(me, 43.75))):
        v = [me[n] - x[n] for n in sorted(me)]
        c = sum(sum(q if d.random() < .5 else -q for q in v) >= sum(v) - 1e-9 for _ in range(20_000)) / 20_000
        print(f"   {name}: {sum(v) / len(v):+.0f} of {len(v)} Bobs (chance {c:.4f}{', YES' if c < .025 else ', no'})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        x, y, z = (V.live("copy", "call", "now", 31_000_002, 900, 300, q) for q in (True, True, "window"))
        print("the same life twice:", x["exams"] == y["exams"] and x["life"] == y["life"], "| looking changes nothing else:", x["life"] == z["life"], "| scenes in 900 steps", len(x["went"][0]) + len(x["went"][1]), "| last exam", x["exams"][-1], "| donor of the last:", V.beside(V.BOBS[-1]))
    elif a[0] == "run":
        jobs, t, n = [j for w in V.WAYS for i in V.BOBS if not V.file(*(j := ("copy", "call", w, i))).exists()], time.time(), 0
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=4) as ex:
            for first in (True, False):
                for q in as_completed([ex.submit(job, *j) for j in jobs if (j[2] == "now") == first]):
                    (j, sec), n = q.result(), n + 1
                    if n % 6 == 0:
                        print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("CALL DONE", flush=True)
    elif a[0] == "show":
        show()
    else:
        second()
