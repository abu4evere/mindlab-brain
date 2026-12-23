"""After gaps_analyse.py showed that draft v1's pull would change a third to a half of his settled choices (his best two buttons are
often almost equal): which shape of "old tests go stale" gives a small, known cost? Same open-loop replay, clock = visits to the
situation (council: ChatGPT). ramp p: strongest x min(1, n/T)^p; mark: nothing until n = T visits, then the full pull (DeepSeek)."""
import sys
import numpy as np
from gaps_analyse import NEVER, new, same
from portable_path import ButtonWorld, life_seed


def replay(R, T, f):
    visits, last, out = {}, {}, []
    for k, t, r, a, h, mf, *x in R:
        r, a = int(r), int(a); s, pull = np.array(x[:5]), np.array(x[5:10]); visits[r] = visits.get(r, 0) + 1
        n = np.array([visits[r] - last.get((r, b), -NEVER) for b in range(5)])
        score = s + np.maximum(pull, mf * f(np.minimum(1, n / T))); c = int(np.argmax(score)); test = score[c] > score[a] + 1e-9
        out.append((k, t, c if test else -1, s[a] + pull[a] - s[c] - pull[c])); last[(r, c if test else a)] = visits[r]
    return out


def good(s, k):
    w = ButtonWorld(); w.reset(life_seed(s, k)); f = w.roles.index("feeder")
    return {f} | {b for b in range(5) if w.roles[b] == "switch" and w.lamp_of[b] == w.enabling_lamp}


SHAPES = {"ramp 1/2": np.sqrt, "ramp 1": lambda u: u, "ramp 2": lambda u: u * u, "mark": lambda u: (u >= 1) * 1.0}
for name in SHAPES:
    for T in ((1000, 10000) if name == "ramp 1/2" else (100, 300, 1000, 3000) if name != "mark" else (40, 80, 160, 320, 640)):
        c = [[(o[2] >= 0, o[3] if o[2] >= 0 else 0) for o in replay(R, T, SHAPES[name]) if o[1] > 1500] for R in same]
        share = np.mean([np.mean([a for a, _ in q]) for q in c]); lost = np.mean([1000 * np.mean([b for _, b in q]) for q in c])
        n, u = [], []
        for s, d in new:
            out = replay(d["R"], T, SHAPES[name])
            for k, (steps, ok) in enumerate(d["lives"]):
                if k and not ok:
                    q = [o[2] for o in out if o[0] == k and steps - 210 <= o[1] <= steps - 30 and o[2] >= 0]; g = good(s, k); n.append(len(q)); u.append(sum(b in g for b in q))
        print(f"{name:9s} T {T:5d}: tests {share:5.1%} of settled steps, score given up per 1,000 steps {lost:6.1f} | lost lives (13): tests {np.median(n):4.0f}, food buttons {np.median(u):4.0f}, none in {sum(x == 0 for x in u)}")
