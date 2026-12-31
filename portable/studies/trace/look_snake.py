"""Both counts of reach_snake_v1.md, written before its first practice Bob. show(): Student's t over the Bobs. second(): from the raw files and the plan's words, drawing Bobs again 20,000 times; nothing of show()."""
import json

import numpy as np

from snake import ASK, BOBS, LIVES, OUT, file


def show():
    read = lambda w, i: json.loads(file(w, i).read_text())
    N = [i for i in BOBS if all(file(w, i).exists() for w in LIVES)]
    if len(N) < 3:
        return print(len(N), "Bobs are whole yet")
    R, eats = {w: [read(w, i) for i in N] for w in LIVES}, lambda rows: float(np.mean([q[1] for q in rows]))

    def span(v):
        h = {24: 2.069}.get(len(v), 2.2) * v.std(ddof=1) / len(v) ** .5
        return v.mean(), v.mean() - h, v.mean() + h
    say = lambda v: "{:+.1f} [{:+.1f}, {:+.1f}]".format(*span(v))
    X = {w: np.array([eats(r["exam"]) for r in R[w]]) for w in LIVES}
    Y = {(w, q): np.array([eats(r["other"][q]) for r in R[w]]) for w in LIVES for q in ASK}
    line = lambda k, name, v, ok: print(f"  {k} {name:78s} {say(v)}  {'YES' if ok else 'no'}")
    print(f"{len(N)} practice Bobs. Apples a life in Snake, after school: " + ", ".join(f"{w} {v.mean():.1f} (under 4: {int((v < 4).sum())})" for w, v in X.items()))
    line("L1", "uncut loses Snake again: less than the copy as he was", X["uncut"] - X["copy"], span(X["uncut"] - X["copy"])[2] < 0)
    line("L2", "cut keeps Snake: cut minus the copy as he was, above -1.9", X["cut"] - X["copy"], span(X["cut"] - X["copy"])[1] > -1.9)
    line("L3", "cut more than uncut", X["cut"] - X["uncut"], span(X["cut"] - X["uncut"])[1] > 0)
    line("L4", "half (b = .5) keeps Snake: above -1.9", X["half"] - X["copy"], span(X["half"] - X["copy"])[1] > -1.9)
    print(" the lessons drawn from the very same moments; in the lives of: " + "; ".join(f"{w}: " + ", ".join(f"{q} {Y[w, q].mean():.1f}" for q in ASK) for w in LIVES))
    a = Y["copy", ".9"] - Y["copy", "0"]
    line("L5", "from the OLD copy's moments the uncut lesson does worse than his own", a, span(a)[2] < 0)
    a, b = Y["copy", ".9 cut"] - Y["copy", ".9 moved"], Y["uncut", ".9 cut"] - Y["uncut", ".9 moved"]
    line("L6", "cut where he did not do his best, more than as many cuts elsewhere (both lives)", (a + b) / 2, span((a + b) / 2)[1] > 0)
    print("     told: in the old copy's life " + say(a) + ", in the uncut one's " + say(b))
    a = Y["copy", "0"] - Y["uncut", "0"]
    print("  told only: the old lesson, from the old copy's moments minus from the uncut one's (what his life itself cost him) " + say(a))
    for w in LIVES:
        h = np.array([[r["held"]["school"][0] / r["held"]["school"][1]] + [r["held"][q] > 2e-3 for q in ASK] + [r["held"]["school"][2] / 100] for r in R[w]], float).mean(0)
        b = np.array([np.mean(r["buttons"]) for r in R[w]])
        print(f"  {w:6s} Snake again {np.mean([eats(r['exam again']) for r in R[w]]):4.1f}; school, first and last 10 lives {np.mean([eats(r['school'][:10]) for r in R[w]]):.1f} {np.mean([eats(r['school'][30:]) for r in R[w]]):.1f}; Button World hunger {b.mean():.1f}; lines held tighter, of 100: in school {100 * h[0]:.0f}, asked " + " ".join(f"{q}: {100 * v:.0f}" for q, v in zip(ASK, h[1:])) + f"; cuts, of 100 steps {100 * h[-1]:.0f}")


def second():
    import random
    d, got = random.Random(5), {}
    for w in ("copy", "uncut", "cut", "half"):
        for p in sorted((OUT / w).glob("*.json")):
            r = json.loads(p.read_text())
            got[w, "lived", p.stem] = sum(q[1] for q in r["exam"]) / len(r["exam"])
            for k, rows in r["other"].items():
                got[w, k, p.stem] = sum(q[1] for q in rows) / len(rows)
    ids = sorted({k[2] for k in got if k[0] == "copy"} & {k[2] for k in got if k[0] == "uncut"} & {k[2] for k in got if k[0] == "cut"} & {k[2] for k in got if k[0] == "half"})

    def tell(name, f, ok):
        v = [f(i) for i in ids]
        m = sorted(sum(d.choice(v) for _ in v) / len(v) for _ in range(20_000))
        lo, hi = m[500], m[19_499]
        print(f"  {name}: {sum(v) / len(v):+.1f} [{lo:+.1f}, {hi:+.1f}] of {len(v)} Bobs {'YES' if ok(lo, hi) else 'no'}")
    g = lambda w, k: lambda i: got[w, k, i]
    tell("L1", lambda i: g("uncut", "lived")(i) - g("copy", "lived")(i), lambda lo, hi: hi < 0)
    tell("L2", lambda i: g("cut", "lived")(i) - g("copy", "lived")(i), lambda lo, hi: lo > -1.9)
    tell("L3", lambda i: g("cut", "lived")(i) - g("uncut", "lived")(i), lambda lo, hi: lo > 0)
    tell("L4", lambda i: g("half", "lived")(i) - g("copy", "lived")(i), lambda lo, hi: lo > -1.9)
    tell("L5", lambda i: g("copy", ".9")(i) - g("copy", "0")(i), lambda lo, hi: hi < 0)
    tell("L6", lambda i: (g("copy", ".9 cut")(i) - g("copy", ".9 moved")(i) + g("uncut", ".9 cut")(i) - g("uncut", ".9 moved")(i)) / 2, lambda lo, hi: lo > 0)
