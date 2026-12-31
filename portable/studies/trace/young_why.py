"""Why do 2,500 steps of moves thrown by dice spoil even the grown-up lesson? (young_v1.md, a look afterwards, nothing planned before; no new Bob: some of young.py live once more, number for number)
For each lesson: how tightly the lines had to be held (own_eyes.py: ten times tighter until no moment is worth more than can be), and in the exam: apples, steps lived, how it ended.
  python young_why.py workers"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import young as Y


def look(i):
    import look44
    holds, asked, real, was = [], [], Y.T.K.worths, look44.Bob.exam

    def worths(X, a, g, nxt, live, goes, k, hold, b, cut):
        holds.append(hold)
        return real(X, a, g, nxt, live, goes, k, hold, b, cut)
    drawn = Y.drawn

    def one(p, on):
        out = drawn(p, on)
        tight.append(holds[-1])
        return out
    tight = []

    def exam(self, seed, rooms):
        out = was(self, seed, rooms)
        if out[0] is not None:                                              # the 2,500 steps give nothing back
            asked.append((float(np.mean([x[0] for x in out])), float(np.mean([x[1] for x in out]))))
        return out
    Y.T.K.worths, Y.drawn, look44.Bob.exam = worths, one, exam
    r = Y.live(i)
    names = [k for k in r["exam"]]
    asked = asked[-len(names):]
    order = ["good", "small", "young"] + [f"{a} + lived by the {b}" for b in ("good", "young", "dice") for a in ("good", "small", "young")] + ["young + half and half"]
    return i, r, dict(zip(order, tight)), dict(zip(names, asked))


if __name__ == "__main__":
    ids = [i for i in Y.BOBS if json.loads(Y.place(i).read_text())["exam"]][:8]
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        all_ = [q for q in ex.map(look, ids)]
    print("lives of before, number for number:", sum(r["exam"] == json.loads(Y.place(i).read_text())["exam"] for i, r, _, _ in all_), "of", len(all_))
    for name in ("good", "good + lived by the good", "good + lived by the young", "good + lived by the dice", "young", "young + lived by the young", "young + lived by the good", "young + lived by the dice"):
        print(f"{name:28s} apples {np.mean([a[name][1] for *_, a in all_]):5.1f} | steps lived {np.mean([a[name][0] for *_, a in all_]):4.0f} of 600 | held {[t[name] for _, _, t, _ in all_]}")
