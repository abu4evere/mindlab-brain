"""The second count for fifth_number_v1.md, written before any counted life was read. It shares no code with trust.py: reads the saved lives and counts anew, the slow way.
  python trust_second.py show 1100 1116 | compare 1150 1198"""
import json
import random
import statistics as st
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output" / "trust"


def lands(arm, a, b):
    for s in range(a, b):
        p = OUT / arm / f"{s}.json"
        if p.exists():
            yield s, json.loads(p.read_text())


def last(life, steps):
    """How many of the last tenth of all steps this one lived in."""
    begin, end = life["born"], life["born"] + life["lived"]
    return max(0, min(end, steps) - max(begin, steps * 9 // 10))


def mean_at_end(lives, steps, what):
    top = sum(what[x["name"]] * last(x, steps) for x in lives)
    return top / sum(last(x, steps) for x in lives)


def show(a, b):
    for arm in ("trust", "sham"):
        L = [(s, r) for s, r in lands(arm, a, b) if r["alive"]]
        for what in ("trust", "nothing"):
            real = st.mean(mean_at_end(r["lives"], r["steps"], {x["name"]: x[what] for x in r["lives"]}) for _, r in L)
            dice, luck = random.Random(f"{arm}{what}"), []
            for _ in range(600):
                one = []
                for _, r in L:
                    v = {}
                    for x in sorted(r["lives"], key=lambda x: x["name"]):
                        v[x["name"]] = v[x["parent"]] + dice.gauss(0, .1) if x["parent"] >= 0 else 0.0
                    one.append(mean_at_end(r["lives"], r["steps"], v))
                luck.append(st.mean(one))
            luck.sort()
            print(f"{arm} {what}: {len(L)} lands, at the end {real:+.3f}; dice alone {luck[3]:+.3f} to {luck[-4]:+.3f}; {sum(l >= real for l in luck)} of 600 throws as high")


def compare(a, b):
    kinds = [f"{w}_among_{m}" for w in ("ordinary", "late") for m in ("ordinary", "late")]
    R = {k: dict(lands(k, a, b)) for k in kinds}
    S = sorted(set.intersection(*(set(R[k]) for k in kinds)))
    print(len(S), "lands")
    for what in ("children", "lived", "meals"):
        m = {}
        for k in kinds:
            for s in S:
                asked = [x[what] for x in R[k][s]["lives"] if x["parent"] == -1 and x["asked"]]
                assert len(asked) == 12
                m[k, s] = sum(asked) / 12 * (100 if what == "children" else 1)
        print(what, {k: round(st.mean(m[k, s] for s in S), 2) for k in kinds})
        for name, x, y in (("bar went up", "ordinary_among_late", "ordinary_among_ordinary"), ("climbed", "late_among_late", "ordinary_among_late"), ("late among ordinary", "late_among_ordinary", "ordinary_among_ordinary"), ("where it ends", "late_among_late", "ordinary_among_ordinary")):
            d, dice = [m[x, s] - m[y, s] for s in S], random.Random(name + what)
            boot = sorted(st.mean(dice.choices(d, k=len(d))) for _ in range(4000))
            print(f"   {name}: {st.mean(d):+.2f} [{boot[20]:+.2f}, {boot[-21]:+.2f}]")


if __name__ == "__main__":
    dict(show=show, compare=compare)[sys.argv[1]](int(sys.argv[2]), int(sys.argv[3]))
