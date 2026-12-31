"""Both counts of late_food_v1.md, written before its first practice Bob. show(): Student's t over the Bobs. second(): from the raw files and the plan's words, signs turned by dice, one-sided .025; nothing of show()."""
import json

import numpy as np

from late_food import AFTER, BOBS, JOBS, OUT, file

T = {24: 2.069, 12: 2.201, 6: 2.571, 4: 3.182, 3: 4.303}
WHEN = (6_000, 8_000)


def show():
    read = lambda *j: json.loads(file(*j).read_text())
    N = [i for i in BOBS if all(file(*j, i).exists() for j in JOBS)]
    if len(N) < 3:
        return print(len(N), "Bobs are whole yet")
    R = {j: [read(*j, i) for i in N] for j in JOBS}

    def first(who, after, way="own", lesson=1, when=WHEN):
        """good first minus bad first, of 100 tries; lesson 1 his own lines, 2 the other lesson from the same moments"""
        return np.array([100 / 12 * np.mean([[g - b for g, b in e[lesson]] for e in r["exams"] if e[0] in when]) for r in R[who, after, way]])

    def span(v):
        h = T.get(len(v), 2.07) * v.std(ddof=1) / len(v) ** .5
        return v.mean(), v.mean() - h, v.mean() + h
    say = lambda v: "{:+.0f} [{:+.0f}, {:+.0f}]".format(*span(v))
    ok = {}

    def line(key, name, v, least=0.0):
        ok[key] = span(v)[1] > least
        print(f"  {key:3s} {name:92s} {say(v)}  {'YES' if ok[key] else 'no'}")
    print(f"{len(N)} practice Bobs. Of 100 tries: bites the good fruit first minus bites the bad one first")
    for a, tag in (("4", "a"), ("dice", "b")):
        print(f" food works {'4 steps' if a == '4' else '2 to 6 steps, by dice,'} after the bite")
        me = first("reach9", a)
        line("1" + tag, "the new copy goes to the good one", me)
        line("2" + tag, f"more than the copy as he was ({say(first('copy', a))})", me - first("copy", a))
        line("3" + tag, f"more than who gets as much, but by the bites of another ({say(first('reach9', a, 'given'))})", me - first("reach9", a, "given"))
        old, new = (first("copy", a, lesson=1) + first("reach9", a, lesson=2)) / 2, (first("copy", a, lesson=2) + first("reach9", a, lesson=1)) / 2
        line("4" + tag, f"same moments, other lesson: from the very same moments the lesson that reaches back ({say(new)}) more than the old ({say(old)})", new - old)
        print("      =>", "HE FINDS OUT WHICH FOOD IS GOOD ALTHOUGH IT WORKS LATE, AND THE REACH DOES IT" if all(ok[k + tag] for k in "1234") else "he does better with the reach, not shown that the lesson itself is better" if all(ok[k + tag] for k in "123") else "not shown")
    print(" food works at once")
    line("5", f"kept: new copy ({say(first('reach9', '0'))}) minus the copy as he was ({say(first('copy', '0'))}), above -10", first("reach9", "0") - first("copy", "0"), -10)
    print(" is it the lateness that the reach mends, or does it help everywhere?")
    line("6", "what the reach adds at 4 steps, more than what it adds at once", first("reach9", "4") - first("copy", "4") - first("reach9", "0") + first("copy", "0"))
    print(" second question: the lesson cut where he did not do what he now thinks best")
    for a, tag in (("4", "a"), ("dice", "b")):
        line("7" + tag, f"cut, {a}: goes to the good one, more than the copy as he was", first("cut9", a) - first("copy", a))
        print(f"      cut {say(first('cut9', a))}; uncut minus cut {say(first('reach9', a) - first('cut9', a))}: " + ("uncut is better" if span(first("reach9", a) - first("cut9", a))[1] > 0 else "cut is better" if span(first("cut9", a) - first("reach9", a))[1] > 0 else "no difference shown"))
    print(" TOLD ONLY")
    print(f"  8 steps after: new copy {say(first('reach9', '8'))}, the copy as he was {say(first('copy', '8'))}, new more than old {say(first('reach9', '8') - first('copy', '8'))}")
    print(f"  Bob himself: at once {say(first('bob', '0'))}, 4 steps after {say(first('bob', '4'))}")
    print("  newborns (2 steps old): " + ", ".join(f"{w} {say(first(w, '4', when=(2,)))}" for w in ("copy", "reach9", "bob")))
    print("  in his life, last 2,000 steps, for 1,000 steps: good fruits, bad ones, hunger (0 to 100); bodies in the whole life; how hungry he was when good things came, when bad ones came")
    for w, a, y in JOBS:
        L = np.array([np.mean([q[1:4] for q in r["life"][-2:]], 0) for r in R[w, a, y]])
        print(f"    {w:7s} {a:5s} {y:6s} {L[:, 0].mean():4.0f} {L[:, 1].mean():4.0f} {100 * L[:, 2].mean():4.0f}   {np.mean([r['bodies'] for r in R[w, a, y]]):4.0f}   {' '.join(f"{100 * np.mean([h for r in R[w, a, y] for t, g, h in r['came'] if g == k and t > 6_000] or [np.nan]):3.0f}" for k in (1, 0))}")


def second():
    import random
    d = random.Random(11)

    def raw(who, way, after, which):
        out = {}
        for p in sorted((OUT / who / f"{way}_{after}").glob("*.json")):
            good = bad = tries = 0
            for e in json.loads(p.read_text())["exams"]:
                if e[0] in (6000, 8000):
                    for g, b in e[which]:
                        good, bad, tries = good + g, bad + b, tries + 12
            out[int(p.stem)] = 100 * (good - bad) / tries
        return out

    def tell(name, v, least=0.0):
        v = [x - least for x in v]
        c = sum(sum(x if d.random() < .5 else -x for x in v) >= sum(v) - 1e-9 for _ in range(20_000)) / 20_000
        print(f"  {name}: {sum(v) / len(v) + least:+.1f} of {len(v)} Bobs (chance {c:.4f}{', YES' if c < .025 else ', no'})")
    for a in ("4", "dice"):
        n, o, g = raw("reach9", "own", a, 1), raw("copy", "own", a, 1), raw("reach9", "given", a, 1)
        n2, o2 = raw("reach9", "own", a, 2), raw("copy", "own", a, 2)
        ids = sorted(set(n) & set(o) & set(g))
        tell(f"1 {a}", [n[i] for i in ids]), tell(f"2 {a}", [n[i] - o[i] for i in ids]), tell(f"3 {a}", [n[i] - g[i] for i in ids])
        tell(f"4 {a}", [(n[i] + o2[i] - o[i] - n2[i]) / 2 for i in ids])
    n, o = raw("reach9", "own", "0", 1), raw("copy", "own", "0", 1)
    tell("5 kept", [n[i] - o[i] for i in sorted(set(n) & set(o))], -10)
    n4, o4 = raw("reach9", "own", "4", 1), raw("copy", "own", "4", 1)
    tell("6 lateness", [n4[i] - o4[i] - n[i] + o[i] for i in sorted(set(n) & set(o) & set(n4) & set(o4))])
    for a in ("4", "dice"):
        c, o = raw("cut9", "own", a, 1), raw("copy", "own", a, 1)
        tell(f"7 cut {a}", [c[i] - o[i] for i in sorted(set(c) & set(o))])
