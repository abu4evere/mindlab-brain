"""Practice, check lands only: a whole life of 8,000 steps with children, for the copy of life_lines_v1.md beside Bob himself and the ones the land chose (trust 1.43, fifth_number_v1.md). Children are of their parent's kind, nothing changes at birth.
  python whole_life.py run workers alike        12 newborns of one kind on an empty land
  python whole_life.py run workers mixed        48 newborns, 12 of one kind among 36 of another
  python whole_life.py show"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

import own_eyes as O
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "growing"))
import trust as T  # noqa: E402

KINDS, OUT = {"own": 0.0, "late": 1.43, "copy": 100.0, "steps": 200.0}, O.OUT / "whole"
FORM, LANDS = {100.0: "both alone again need held", 200.0: "both alone again need slow .1"}, range(77, 82)
MIXED = (("copy", "late"), ("late", "late"), ("late", "copy"), ("copy", "copy"))
plain, W = T.born, O.W


def born(kind, seed, sham):
    return plain(kind, seed, sham) if kind < 50 else O.copy_(FORM[kind], W.born(T.FIRST_PARENT, seed, "own"), seed)


def job(who, among, s):
    T.born, p = born, OUT / f"{who}_among_{among}" / f"{s}.json"
    if among == "alike":
        first, asked = [KINDS[who]] * 12, range(12)
    else:
        asked = np.random.default_rng([s, 98]).permutation(48)[:12].tolist()
        first = [KINDS[who if i in asked else among] for i in range(48)]
    r = T.live(s, 8_000, first, 9_200_000 + 10_000 * s, step=0.0)
    for x in r["lives"]:
        x["asked"] = x["parent"] < 0 and x["name"] in asked
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(r))
    return who, among, s, r


def show():
    for d in sorted(OUT.iterdir()):
        R = [json.loads(p.read_text()) for p in sorted(d.glob("*.json"))]
        if R:
            m = lambda f: [round(float(np.mean([f(x) for x in r["lives"] if x["asked"]])), 1) for r in R]
            print(f"{d.name:20s} {len(R)} lands | children of 100: {np.mean(m(lambda x: 100 * x['children'])):6.1f} {m(lambda x: 100 * x['children'])} | steps lived {np.mean(m(lambda x: x['lived'])):6.0f} {m(lambda x: x['lived'])} | meals in 2,000 steps {np.mean(m(lambda x: x['meals'])):5.1f} | alive at the end, all kinds {[r['alive'] for r in R]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        jobs = [(k, "alike", s) for s in LANDS for k in KINDS] if a[2] == "alike" else [(*h, s) for s in LANDS for h in MIXED]
        jobs = [j for j in jobs if not (OUT / f"{j[0]}_among_{j[1]}" / f"{j[2]}.json").exists()]
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=2) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                w, among, s, r = q.result()
                print(f"{time.strftime('%H:%M:%S')} {w} among {among} {s}: {r['alive']} alive, {r['seconds']:.0f} s; {n} of {len(jobs)}", flush=True)
        print("WHOLE DONE", flush=True)
    show()
