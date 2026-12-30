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
from portable.worlds.seeds import STEPS  # noqa: E402

KINDS, OUT = {"own": 0.0, "late": 1.43, "copy": 100.0, "steps": 200.0, "plain": 300.0, "wrong": 400.0, "mixed": 500.0, "slow": 600.0}, O.OUT / "whole"
FORM, LANDS = {100.0: "both alone again need held", 200.0: "both alone again need slow .1", 300.0: "both alone again held", 400.0: "both alone again need held wrong", 500.0: "both alone again held mixed", 600.0: "both alone again slow .1"}, range(77, 82)
MIXED = (("copy", "late"), ("late", "late"), ("late", "copy"), ("copy", "copy"))
MIXED2 = (("plain", "late"), ("late", "plain"), ("plain", "plain"))
plain, W = T.born, O.W


where = lambda who, among, s: O.OUT / {"alike": "whole_counted", "asked": "whole_asked"}.get(among, "whole") / f"{who}_among_{among}" / f"{s}.json"


def born(kind, seed, sham):
    if kind < 50:
        return plain(kind, seed, sham)
    ag = O.copy_(FORM[kind], W.born(T.FIRST_PARENT, seed, "own"), seed)
    Counted.minds[seed % 10_000] = ag.adds
    return ag


def beside(land, b):
    """The moves (0 left, 1 ahead, 2 right) by which he would bite a ripe good fruit now."""
    out = []
    for a in range(3):
        d = STEPS[(b.heading + a - 1) % 4]
        r, c = b.at[0] + d[0], b.at[1] + d[1]
        if 0 <= r < land.laws.size and 0 <= c < land.laws.size and land.kind[r, c] == land.good and land.wait[r, c] <= 0 and all(o.at != (r, c) for o in land.bodies):
            out.append(a)
    return out


class Counted(T.long.QuickGround):
    """The same land; it only writes down how hungry he was before each good bite, and what of the time he was full."""
    book, minds, same = {}, {}, {}

    def step(self, moves):
        was = [(b, b.hunger) for b in self.bodies]
        for b, a in zip(self.bodies, moves):                                # a good ripe fruit one step away: does he go? And his lines alone, in the very same moment, had he felt full, half hungry, hungrier?
            p = Counted.minds.get(b.k)
            if p is not None and p.x is not None and p.R is not None and (good := beside(self, b)):
                w = lambda h: int(np.argmax(p.R @ (p.x if not p.need else np.concatenate([p.x, p.x * h])))) in good
                q = Counted.same.setdefault(int(b.hunger >= .05) + int(b.hunger >= .3), [0] * 5)
                for i, v in enumerate((1, a in good, w(0.0), w(.3), w(.6))):
                    q[i] += v
        out = super().step(moves)
        for b, h in was:
            q = Counted.book.setdefault(b.k, [0] * 6 + [0.0])
            i = int(h >= .05) + int(h >= .3)
            q[i] += 1
            q[3 + i] += b.ate == 1
            q[6] += (b.ate == 1) * (1 - self.laws.waste) * max(0.0, self.laws.meal - h)
        return out


T.long.QuickGround = Counted


def life(who, among, s, numbers):
    Counted.book, Counted.minds, Counted.same = {}, {}, {}
    T.born = born
    if among in ("alike", "asked"):
        first, asked = [KINDS[who]] * 12, range(12)
    else:
        asked = np.random.default_rng([s, 98]).permutation(48)[:12].tolist()
        first = [KINDS[who if i in asked else among] for i in range(48)]
    r = T.live(s, 8_000, first, numbers, step=0.0)
    for x in r["lives"]:
        x["asked"] = x["parent"] < 0 and x["name"] in asked
        x["by_hunger"] = [round(float(q), 3) for q in Counted.book[x["name"]]]          # steps, then good bites: full (hunger under .05), a little, hungry (.3 and more); fat he put on
    r["same"] = {str(k): [int(x) for x in v] for k, v in Counted.same.items()}
    return r


def job(who, among, s):
    r, p = life(who, among, s, 9_200_000 + 10_000 * s), where(who, among, s)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(r))
    return who, among, s, r


def show():
    for d in sorted(OUT.iterdir()):
        R = [json.loads(p.read_text()) for p in sorted(d.glob("*.json"))]
        if R:
            m = lambda f: [round(float(np.mean([f(x) for x in r["lives"] if x["asked"]])), 1) for r in R]
            if all("by_hunger" in x for r in R for x in r["lives"]):
                b = np.sum([x["by_hunger"] for r in R for x in r["lives"] if x["asked"]], 0)
                print(f"{d.name:20s} of his time full {100 * b[0] / b[:3].sum():.0f}, a little hungry {100 * b[1] / b[:3].sum():.0f}, hungry {100 * b[2] / b[:3].sum():.0f} | good bites in 100 steps, full {100 * b[3] / b[0]:.2f}, a little {100 * b[4] / b[1]:.2f}, hungry {100 * b[5] / b[2]:.2f} | of his good bites {100 * b[3] / b[3:6].sum():.0f} of 100 when full | fat put on in 1,000 steps {1000 * b[6] / b[:3].sum():.2f}")
            for h, name in (("0", "full"), ("1", "a little hungry"), ("2", "hungry")):
                q = np.sum([r["same"][h] for r in R if h in r.get("same", {})], 0)
                if np.size(q) == 5:
                    print(f"{'':20s} a good fruit one step away while {name} ({q[0]} times): he goes {100 * q[1] / q[0]:.0f} of 100; his lines alone, the same moments, had he felt 0, .3, .6: {100 * q[2] / q[0]:.0f}, {100 * q[3] / q[0]:.0f}, {100 * q[4] / q[0]:.0f}")
            print(f"{d.name:20s} {len(R)} lands | children of 100: {np.mean(m(lambda x: 100 * x['children'])):6.1f} {m(lambda x: 100 * x['children'])} | steps lived {np.mean(m(lambda x: x['lived'])):6.0f} {m(lambda x: x['lived'])} | meals in 2,000 steps {np.mean(m(lambda x: x['meals'])):5.1f} | alive at the end, all kinds {[r['alive'] for r in R]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    OUT = O.OUT / ("whole_counted" if "counted" in a else "whole_asked" if "asked" in a else "whole")
    if a[0] == "run":
        jobs = [(k, a[2], s) for s in LANDS for k in KINDS if KINDS[k] < 450 and (a[2] == "alike" or KINDS[k] >= 100)] if a[2] in ("alike", "asked") else [(*h, s) for s in LANDS for h in (MIXED2 if a[2] == "mixed2" else MIXED)]
        jobs = [j for j in jobs if not where(*j).exists()]
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=2) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                w, among, s, r = q.result()
                print(f"{time.strftime('%H:%M:%S')} {w} among {among} {s}: {r['alive']} alive, {r['seconds']:.0f} s; {n} of {len(jobs)}", flush=True)
        print("WHOLE DONE", flush=True)
    show()
