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

KINDS, OUT = {"own": 0.0, "late": 1.43, "copy": 100.0, "steps": 200.0, "plain": 300.0}, O.OUT / "whole"
FORM, LANDS = {100.0: "both alone again need held", 200.0: "both alone again need slow .1", 300.0: "both alone again held"}, range(77, 82)
MIXED = (("copy", "late"), ("late", "late"), ("late", "copy"), ("copy", "copy"))
plain, W = T.born, O.W


where = lambda who, among, s: O.OUT / ("whole_counted" if among == "alike" else "whole") / f"{who}_among_{among}" / f"{s}.json"


def born(kind, seed, sham):
    return plain(kind, seed, sham) if kind < 50 else O.copy_(FORM[kind], W.born(T.FIRST_PARENT, seed, "own"), seed)


class Counted(T.long.QuickGround):
    """The same land; it only writes down how hungry he was before each good bite, and what of the time he was full."""
    book = {}

    def step(self, moves):
        was = [(b, b.hunger) for b in self.bodies]
        out = super().step(moves)
        for b, h in was:
            q = Counted.book.setdefault(b.k, [0] * 6 + [0.0])
            i = int(h >= .05) + int(h >= .3)
            q[i] += 1
            q[3 + i] += b.ate == 1
            q[6] += (b.ate == 1) * (1 - self.laws.waste) * max(0.0, self.laws.meal - h)
        return out


T.long.QuickGround = Counted


def job(who, among, s):
    Counted.book = {}
    T.born, p = born, where(who, among, s)
    if among == "alike":
        first, asked = [KINDS[who]] * 12, range(12)
    else:
        asked = np.random.default_rng([s, 98]).permutation(48)[:12].tolist()
        first = [KINDS[who if i in asked else among] for i in range(48)]
    r = T.live(s, 8_000, first, 9_200_000 + 10_000 * s, step=0.0)
    for x in r["lives"]:
        x["asked"] = x["parent"] < 0 and x["name"] in asked
        x["by_hunger"] = [round(float(q), 3) for q in Counted.book[x["name"]]]          # steps, then good bites: full (hunger under .05), a little, hungry (.3 and more); fat he put on
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(r))
    return who, among, s, r


def show():
    for d in sorted((OUT.parent / "whole_counted" if "counted" in sys.argv else OUT).iterdir()):
        R = [json.loads(p.read_text()) for p in sorted(d.glob("*.json"))]
        if R:
            m = lambda f: [round(float(np.mean([f(x) for x in r["lives"] if x["asked"]])), 1) for r in R]
            if all("by_hunger" in x for r in R for x in r["lives"]):
                b = np.sum([x["by_hunger"] for r in R for x in r["lives"] if x["asked"]], 0)
                print(f"{d.name:20s} of his time full {100 * b[0] / b[:3].sum():.0f}, a little hungry {100 * b[1] / b[:3].sum():.0f}, hungry {100 * b[2] / b[:3].sum():.0f} | good bites in 100 steps, full {100 * b[3] / b[0]:.2f}, a little {100 * b[4] / b[1]:.2f}, hungry {100 * b[5] / b[2]:.2f} | of his good bites {100 * b[3] / b[3:6].sum():.0f} of 100 when full | fat put on in 1,000 steps {1000 * b[6] / b[:3].sum():.2f}")
            print(f"{d.name:20s} {len(R)} lands | children of 100: {np.mean(m(lambda x: 100 * x['children'])):6.1f} {m(lambda x: 100 * x['children'])} | steps lived {np.mean(m(lambda x: x['lived'])):6.0f} {m(lambda x: x['lived'])} | meals in 2,000 steps {np.mean(m(lambda x: x['meals'])):5.1f} | alive at the end, all kinds {[r['alive'] for r in R]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "counted" in a:
        OUT = O.OUT / "whole_counted"
    if a[0] == "run":
        jobs = [(k, "alike", s) for s in LANDS for k in KINDS] if a[2] == "alike" else [(*h, s) for s in LANDS for h in MIXED]
        jobs = [j for j in jobs if not where(*j).exists()]
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=2) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                w, among, s, r = q.result()
                print(f"{time.strftime('%H:%M:%S')} {w} among {among} {s}: {r['alive']} alive, {r['seconds']:.0f} s; {n} of {len(jobs)}", flush=True)
        print("WHOLE DONE", flush=True)
    show()
