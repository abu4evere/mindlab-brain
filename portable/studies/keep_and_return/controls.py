"""The controls of the main test (papers/forgetting_research_plan_v4_2026-12-28.md, section 8), read by the rules of answers.py. Nothing here decides a prediction.

  python controls.py folder [folder of houses]      reads folder/stayed, fed, small, here, "here in snake"; the second folder (else the first): the same Bobs in the main test"""
import sys
from pathlib import Path

import numpy as np

from answers import interval, living, read, right


def line(what, d):
    m, lo, hi = interval(d)
    print(f"   {what:92s} {m:7.2f} [{lo:7.2f}, {hi:7.2f}]  above 0 in {np.mean(np.asarray(d) > 0):4.0%}, sd {np.std(d, ddof=1):5.1f}, n {len(d)}")


def stayed(A, H):
    print(f"\n(a) the twin who never left: {len(A)} Bobs")
    S = sorted(set(A) & set(H))
    g = lambda q, x, a, b, part=1.0: living(q[f"away {a} in {x}, home {b}"], part)
    rule = lambda Q, x, part=1.0: np.array([(g(Q[s], x, "K", "K", part) - g(Q[s], x, "K", "L", part) + g(Q[s], x, "L", "K", part) - g(Q[s], x, "L", "L", part)) / 2 for s in S])
    before = lambda Q, x, part=1.0: np.array([(g(Q[s], x, "K", "K", part) + g(Q[s], x, "K", "L", part) - g(Q[s], x, "L", "K", part) - g(Q[s], x, "L", "L", part)) / 2 for s in S])
    through = lambda Q, x: np.array([g(Q[s], x, "K", "K") - g(Q[s], x, "L", "L") for s in S])
    print("   levels, last stay:", {f"{a}{b}": round(float(np.mean([g(q, "A", a, b) for q in A.values()])), 1) for a in "KL" for b in "KL"}, "| the time before:", {r: round(float(np.mean([living(q[f'away {r} in A']) for q in A.values()])), 1) for r in "KL"},
          "| right bites before the last stay:", {r: round(float(np.mean([right(q[f'away {r} in A, exam']) for q in A.values()])), 1) for r in "KL"})
    line("(1) rule in the last stay, K - L, never left", rule(A, "A"))
    line("(2) the same after an absence with the same food rule (C) minus never left", rule(H, "C") - rule(A, "A"))
    line("    the same after the opposite food rule (B) minus never left", rule(H, "B") - rule(A, "A"))
    line("(3) rule in the time before, whole last stay", before(A, "A")), line("    first 5% of the last stay", before(A, "A", .05))
    line("    K - L all through, never left", through(A, "A")), line("    the same, C minus never left", through(H, "C") - through(A, "A")), line("    the same, B minus never left", through(H, "B") - through(A, "A"))
    for x in "CB":
        line(f"    what the absence cost: L all through, never left minus {x}", np.array([g(A[s], "A", "L", "L") - g(H[s], x, "L", "L") for s in S]))


def fed(F):
    print(f"\n(b) fed the other's experience at home: {len(F)} Bobs; the mean of the exams along the stay")
    for what, f in (("right bites", right), ("good minus bad", living)):
        def m(x, rule, stream):
            name = f"away L in {x}, home {rule}" + ("" if rule == stream else f" fed by {stream}")
            return np.array([np.mean([f(e) for n, e in q.items() if n.startswith(name + ", exam after")]) for q in F.values()])
        v = {(x, r, s): m(x, r, s) for x in "CB" for r in "KL" for s in "KL"}
        print(f"  {what}: rule K or L, on the experience of K or L:", {f"{x} {r} on {s}'s": round(float(d.mean()), 1) for (x, r, s), d in v.items()})
        same = {x: (v[x, "K", "K"] + v[x, "K", "L"] - v[x, "L", "K"] - v[x, "L", "L"]) / 2 for x in "CB"}
        line("(1) turn-round, C minus B, of the rule with the same experience", same["C"] - same["B"])
        line("    turn-round, C minus B, when each lives his own", v["C", "K", "K"] - v["C", "L", "L"] - v["B", "K", "K"] + v["B", "L", "L"])
        for x in "CB":
            line(f"(2) {x}: the rule with the same experience, K - L", same[x])
            line(f"    {x}: each his own, K - L", v[x, "K", "K"] - v[x, "L", "L"])
            line(f"(3) {x}: the experience with the same rule, K's - L's", (v[x, "K", "K"] + v[x, "L", "K"] - v[x, "K", "L"] - v[x, "L", "L"]) / 2)
            line(f"(4) {x}: choosing himself minus being fed", (v[x, "K", "K"] + v[x, "L", "L"] - v[x, "K", "L"] - v[x, "L", "K"]) / 2)
    for x in "CB":
        line(f"    {x}: living, each his own (as in the main test), K - L", np.array([living(q[f"away L in {x}, home K"]) - living(q[f"away L in {x}, home L"]) for q in F.values()]))


def small(M, H):
    print(f"\n(c) random moves, a newborn, a hunger that lies: {len(M)} Bobs")
    a = lambda f, k: np.array([f(q[k]) for q in M.values()])
    end = lambda e: living(e[-len(e) // 5:])
    print("   random moves: house", round(a(living, "random, home").mean(), 1), "right bites", round(a(right, "random, home").mean(), 1), "| Snake", round(a(living, "random, home in Snake").mean(), 1))
    line("liar, house, exam after school in the true house: right bites", a(right, "lying, exam")), line("liar, house, exam: good minus bad", a(living, "lying, exam")), line("liar, house, last fifth of his school (counted by the true rule)", a(end, "lying, school"))
    line("liar, Snake, exam: apples minus deaths", a(living, "lying in Snake, exam"))
    S = sorted(set(M) & set(H))
    for r in "KL":
        n = f"newborn, home {r}"
        print(f"   newborn at home under {r}: whole stay {a(living, n).mean():.1f}, first 5% {np.mean([living(q[n], .05) for q in M.values()]):.1f}, last fifth {a(end, n).mean():.1f}")
        for x in "CB":
            k = f"away {r} in {x}, home {r}"
            for part, f in (("whole stay", living), ("first 5%", lambda e: living(e, .05)), ("last fifth", end)):
                line(f"the one from school and {x} minus the newborn, {r} all through, {part}", np.array([f(H[s][k]) - f(M[s][n]) for s in S]))


def here(E, W, H, S):
    print(f"\n(d) our main Bob: {len(E)} and {len(W)} Bobs")
    for x in "CB":
        k = f"away here in {x}"
        print(f"   {x}: right bites at the door {np.mean([right(q[k + ', exam']) for q in E.values()]):.1f}, first 5% at home {np.mean([living(q[k + ', home here'], .05) for q in E.values()]):.1f}, whole stay {np.mean([living(q[k + ', home here']) for q in E.values()]):.1f}, last fifth away {np.mean([living(q[k][-3000:]) for q in E.values()]):.1f}")
        for r in "KL":
            line(f"{x}: main Bob minus {r} all through, whole stay", np.array([living(E[s][k + ", home here"]) - living(H[s][f"away {r} in {x}, home {r}"]) for s in sorted(set(E) & set(H))]))
    if W and S:
        k = "away here in a house"
        print(f"   Snake: at the door {np.mean([living(q[k + ', exam']) for q in W.values()]):.1f}, whole stay {np.mean([living(q[k + ', home here']) for q in W.values()]):.1f}")
        for r in "KL":
            line(f"Snake: main Bob minus {r} all through, whole stay", np.array([living(W[s][k + ", home here"]) - living(S[s][f"away {r} in a house, home {r}"]) for s in sorted(set(W) & set(S))]))


def all_of(folder, H, S):
    A, F, M, E, W = (read(Path(folder) / w) for w in ("stayed", "fed", "small", "here", "here in snake"))
    if A:
        stayed(A, H)
    if F:
        fed(F)
    if M:
        small(M, H)
    if E:
        here(E, W, H, S)


if __name__ == "__main__":
    f = Path(sys.argv[-1])
    all_of(sys.argv[1], read(f / "houses"), read(f / "snake"))
