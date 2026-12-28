"""The answers of the main test (papers/forgetting_research_plan_v4_2026-12-28.md, section 6), worked out only by the rules written there.

  python answers.py folder           reads folder/houses and folder/snake
  python answers.py check            the rules themselves, on made-up numbers whose answer is known

The Bob is the unit: every number below is first one difference inside one Bob, then the mean over the Bobs with its 95% interval (mean +- 1.96 sd / root n)."""
import json
import sys
from pathlib import Path

import numpy as np

HOUSE, SNAKE, FEW = 5.0, 2.0, 5               # the smallest gap that matters: in the houses (per 1,000 steps, and points of right bites), in Snake; fewer bites than FEW in an exam show nothing
FIRST = 0.05                                  # the first part of the stay at home


# --------------------------------------------------------------------------------------------------------------------- the rules
def interval(d):
    d = np.asarray(d, float)
    m, w = d.mean(), 1.96 * d.std(ddof=1) / np.sqrt(len(d))
    return m, m - w, m + w


def more(d, gap):
    """Predicted: more than `gap` (for "less than -gap" give -d)."""
    _, lo, hi = interval(d)
    return "supported" if lo > gap else "disproven" if hi < gap else "inconclusive"


def none(d, gap):
    """Predicted: no difference that matters."""
    _, lo, hi = interval(d)
    return "supported" if -gap < lo and hi < gap else "disproven" if lo > gap or hi < -gap else "inconclusive"


def together(answers):
    return "supported" if all(a == "supported" for a in answers) else "disproven" if "disproven" in answers else "inconclusive"


# --------------------------------------------------------------------------------------------------------------------- the lives
def read(folder):
    """{seed: {name of the part: what happened at every step: 1 a right bite or an apple, -1 a wrong bite or a death, 0 nothing}}"""
    out = {}
    for p in sorted(Path(folder).glob("*.npz")):
        with np.load(p) as f:
            info, at, ev = json.loads(str(f["info"])), 0, f["ev"].astype(float)
        out[info["seed"]] = q = {}
        for name, _, n in info["parts"]:
            q[name], at = ev[at:at + n], at + n
        assert at == len(ev)
    return out


def living(e, part=1.0):
    e = e[:round(part * len(e))]
    return 1000 * e.sum() / len(e)


def right(e):
    """Right bites as a part of all bites, in points; who hardly bites shows nothing: 50, as by guessing."""
    n = np.count_nonzero(e)
    return 100 * (e > 0).sum() / n if n >= FEW else 50.0


def answers(H, S):
    """H, S: the lives in the houses and in the second setting. Gives rows (prediction, part, differences, smallest gap, answer) and the answers of the whole predictions."""
    def h(x, a, b, part=1.0, more=""):        # living at home after house x: rule a while away, rule b at home
        return np.array([living(q[f"away {a} in {x}, home {b}{more}"], part) for q in H.values()])

    def away(x, part=1.0):
        return (h(x, "K", "K", part) + h(x, "K", "L", part) - h(x, "L", "K", part) - h(x, "L", "L", part)) / 2

    def home(x):
        return (h(x, "K", "K") - h(x, "K", "L") + h(x, "L", "K") - h(x, "L", "L")) / 2

    def through(x):
        return h(x, "K", "K") - h(x, "L", "L")

    def door(x):
        return np.array([right(q[f"away K in {x}, exam"]) - right(q[f"away L in {x}, exam"]) for q in H.values()])

    def without(x):
        return h(x, "L", "K", more=", passed over") - h(x, "L", "K")

    def swapped(x):
        return h(x, "L", "K", more=", exchanged") - h(x, "L", "L")
    rows, name = [], {"C": "same rule", "B": "opposite rule"}

    def row(p, what, d, gap, answer):
        rows.append((p, what, d, gap, answer))
    for x in "CB":
        row("P1", f"{name[x]}: right bites at the door, K - L", door(x), HOUSE, more(door(x), HOUSE))
    for x in "CB":
        row("P2", f"{name[x]}: rule while away, first 5% at home", away(x, FIRST), HOUSE, more(away(x, FIRST), HOUSE))
    for x in "CB":
        row("P3", f"{name[x]}: rule while away, whole stay (none that matters)", away(x), HOUSE, none(away(x), HOUSE))
    row("P4a", "same rule: rule at home, whole stay, K - L", home("C"), HOUSE, more(home("C"), HOUSE))
    row("P4b", "opposite rule: rule at home, whole stay, L - K", -home("B"), HOUSE, more(-home("B"), HOUSE))
    row("P5", "turn-round: K - L all through, same minus opposite rule", through("C") - through("B"), HOUSE, more(through("C") - through("B"), HOUSE))
    row("P5", "opposite rule: L - K all through", -through("B"), HOUSE, more(-through("B"), HOUSE))
    row("P5", "same rule: K - L all through is not below -5", through("C"), -HOUSE, more(through("C"), -HOUSE))
    row("P6a", "memories passed over: what it gives, opposite minus same rule", without("B") - without("C"), HOUSE, more(without("B") - without("C"), HOUSE))
    row("P6b", "memories exchanged: the turn-round at home, with its sign turned", swapped("B") - swapped("C"), HOUSE, more(swapped("B") - swapped("C"), HOUSE))
    if S:
        def s(a, b):
            return np.array([living(q[f"away {a} in a house, home {b}"]) for q in S.values()])
        keep, whole = np.array([living(q["away K in a house, exam"]) - living(q["away L in a house, exam"]) for q in S.values()]), s("K", "K") - s("L", "L")
        row("P7", "Snake: apples minus deaths at the door, K - L", keep, SNAKE, more(keep, SNAKE))
        row("P7", "Snake: K - L all through, whole stay (none that matters)", whole, SNAKE, none(whole, SNAKE))
    beside = [("opposite rule: rule at home from the door of L alone, L - K", h("B", "L", "L") - h("B", "L", "K")), ("same rule: rule at home from the door of L alone, K - L", h("C", "L", "K") - h("C", "L", "L")),
              ("memories as they are: the turn-round at home from the door of L", h("C", "L", "K") - h("C", "L", "L") - h("B", "L", "K") + h("B", "L", "L")),
              ("the room they take (taken away minus passed over), same rule", h("C", "L", "K", more=", taken away") - h("C", "L", "K", more=", passed over")),
              ("the room they take (taken away minus passed over), opposite rule", h("B", "L", "K", more=", taken away") - h("B", "L", "K", more=", passed over"))]
    for x in "CB":                             # everything since he left school: the time away in its own house, then home
        t = lambda r: np.array([1000 * (q[f"away {r} in {x}"].sum() + q[f"away {r} in {x}, home {r}"].sum()) / (len(q[f"away {r} in {x}"]) + len(q[f"away {r} in {x}, home {r}"])) for q in H.values()])
        beside.append((f"{name[x]}: all since school, K - L", t("K") - t("L")))
    for start in ("empty state", "state of the end of school", "settled state"):
        for x in "CB":
            beside.append((f"{name[x]}: right bites at the door from the {start}, K - L", np.array([right(q[f"away K in {x}, exam, {start}"]) - right(q[f"away L in {x}, exam, {start}"]) for q in H.values()])))
    return rows, {p: together([r[4] for r in rows if r[0] == p]) for p in dict.fromkeys(r[0] for r in rows)}, beside


def show(folder):
    H, S = read(Path(folder) / "houses"), read(Path(folder) / "snake")
    rows, whole, beside = answers(H, S)
    print(f"{len(H)} Bobs in the houses, {len(S)} in Snake, a house, Snake")
    print("levels at home, whole stay:", {f"{x} {a}{b}": round(float(np.mean([living(q[f'away {a} in {x}, home {b}']) for q in H.values()])), 1) for x in "CB" for a in "KL" for b in "KL"})
    print("right bites, end of school:", round(float(np.mean([right(q["school, exam"]) for q in H.values()])), 1), "| newborn:", round(float(np.mean([right(q["newborn, exam"]) for q in H.values()])), 1))
    print("last fifth of the time away:", {f"{x} {r}": round(float(np.mean([1000 * q[f'away {r} in {x}'][-3000:].mean() for q in H.values()])), 1) for x in "CB" for r in "KL"})
    for p, what, d, gap, a in rows:
        m, lo, hi = interval(d)
        print(f"{p:4s} {what:68s} {m:7.2f} [{lo:7.2f}, {hi:7.2f}] gap {gap:4.1f}  {a}")
    print("WHOLE PREDICTIONS:", whole)
    for what, d in beside:
        m, lo, hi = interval(d)
        print(f"     {what:68s} {m:7.2f} [{lo:7.2f}, {hi:7.2f}]")


def check():
    """Made-up Bobs whose true values are set; the answers must be the ones that follow from the text."""
    dice, ok = np.random.default_rng(1), []
    at = lambda m, sd=10.0, n=480: m + sd * (lambda z: (z - z.mean()) / z.std(ddof=1))(dice.standard_normal(n))      # exactly this mean and spread; half the interval is .89
    for f, m, want in ((more, 5.8, "inconclusive"), (more, 6.0, "supported"), (more, 4.0, "disproven"), (more, 4.2, "inconclusive"), (more, -20, "disproven"), (none, 0, "supported"), (none, 4.0, "supported"), (none, 4.2, "inconclusive"),
                       (none, -4.2, "inconclusive"), (none, 5.8, "inconclusive"), (none, 6.0, "disproven"), (none, -6.0, "disproven")):
        ok.append(f(at(m), 5.0) == want)
    ok += [together(["supported", "supported"]) == "supported", together(["supported", "inconclusive"]) == "inconclusive", together(["inconclusive", "disproven"]) == "disproven"]
    ok += [right(np.array([1, 1, 1, -1, 0, 0])) == 50, right(np.array([1, 1, 1, 1, -1, 0])) == 80, abs(living(np.r_[np.ones(5), np.zeros(95)], .05) - 1000) < 1e-9]
    # whole made-up lives: the level of every stay is set, and with it every answer
    level = {("C", "KK"): 62, ("C", "KL"): 55, ("C", "LK"): 62, ("C", "LL"): 55, ("B", "KK"): 37, ("B", "KL"): 50, ("B", "LK"): 40, ("B", "LL"): 52}

    def made(level, over, swap, first=20, bobs=60):
        H = {}
        for s in range(bobs):
            q = H[s] = {}
            own = dice.normal(0, 5)

            def e(rate, start=0.0, n=15000):
                p = np.full(n, (rate + own) / 1000)
                p[:n // 20] += start / 1000
                return (dice.random(n) < p).astype(float)
            for x in "CB":
                for a in "KL":
                    q[f"away {a} in {x}"] = e(50)
                    for extra in ("", ", empty state", ", state of the end of school", ", settled state"):
                        q[f"away {a} in {x}, exam{extra}"] = np.where(dice.random(3000) < .05, np.where(dice.random(3000) < {"K": .85, "L": .6}[a], 1., -1.), 0.)
                    for b in "KL":
                        q[f"away {a} in {x}, home {b}"] = e(level[x, a + b], first if a == "K" else 0)
                q[f"away L in {x}, home K, passed over"], q[f"away L in {x}, home K, taken away"], q[f"away L in {x}, home K, exchanged"] = e(over[x]), e(over[x] + 4), e(swap[x])
        return H
    _, w, _ = answers(made(level, {"C": 66, "B": 62}, {"C": 42, "B": 60}), None)
    ok.append(w == {"P1": "supported", "P2": "supported", "P3": "supported", "P4a": w["P4a"], "P4b": "supported", "P5": "supported", "P6a": "supported", "P6b": "supported"} and w["P4a"] != "disproven")
    turned = {k: 55 for k in level}
    _, w, _ = answers(made(turned, {"C": 55, "B": 55}, {"C": 55, "B": 55}, first=0), None)
    ok.append([w[k] for k in ("P2", "P3", "P4a", "P4b", "P5", "P6a", "P6b")] == ["disproven", "supported", "disproven", "disproven", "disproven", "disproven", "disproven"])
    print("ok" if all(ok) else "WRONG", ok)


if __name__ == "__main__":
    check() if sys.argv[1] == "check" else show(sys.argv[1])
