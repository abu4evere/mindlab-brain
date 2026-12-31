"""Is there anything in his own kept moments that tells which reach is right here? And is there one lesson that is right in both worlds? (design/portable_brain/which_reach_v1.md)
No new Bob, nothing changed in him: the old copy's lives of late_food.py and cut_all.py are lived once more, number for number, and at 6,000 and 8,000 steps his kept moments are looked at.
  python knows.py check | try workers | tell        24 lives each: food at once, 4, 8 steps after, by dice
  python knows.py ask workers | said                48 others (at once, 4), and only what `tell` chose"""
import copy
import json
import sys
import time

import late_food as F
import gap as P
import numpy as np

T, O, K = F.T, F.T.O, F.T.K
OUT = K.HERE.parents[1] / "output" / "knows"
# name: the reach b, cut or not, how strongly the lines are held (.001 is his own)
LESSONS = {"0": (0.0, False, 1e-3), "0 h.01": (0.0, False, 1e-2), "0 h.1": (0.0, False, .1), ".5": (.5, False, 1e-3), ".9": (.9, False, 1e-3), ".9 h.01": (.9, False, 1e-2), ".9 h.1": (.9, False, .1),
           "cut": (.9, True, 1e-3), "cut h.01": (.9, True, 1e-2), "cut h.1": (.9, True, .1)}
calls = [0]


def lines(p, b, cut, hold):
    """The lines this lesson draws from his moments as they are; he keeps his own."""
    kept, who, was = {q: p.__dict__.get(q) for q in F.LINES}, p.__class__, O.HOLD
    p.__class__, p.b, p.cut, O.HOLD = T.Reach, b, cut, hold
    p.lay()
    out = {q: p.__dict__.get(q) for q in F.LINES}
    p.__class__, O.HOLD = who, was
    p.__dict__.pop("b"), p.__dict__.pop("cut")
    p.__dict__.update(kept)
    return out


def signals(q, k):
    """What he could see himself: both lessons drawn from the first 70 of 100 of his moments and asked about the last 30."""
    X, a, g, live, at = q["X"], q["a"], q["g"], q["live"], q["at"]
    goes = (live > 0) & (np.r_[at[1:], -1] == at + 1)
    G = np.zeros(len(g))
    for t in range(len(g) - 1, -1, -1):
        G[t] = g[t] + (.9 * G[t + 1] if goes[t] else 0.0)
    n = int(.7 * len(g))
    test, go = np.arange(n, len(g) - 40), goes[:n].copy()
    go[-1] = False
    v = np.linalg.solve(X[:n].T @ X[:n] + np.eye(X.shape[1]) * 1e-3 * n, X[:n].T @ G[:n])      # what the moment alone foretells, from the first part only
    rest, out, A = G[test] - X[test] @ v, {}, {}
    corr = lambda x, y: float(np.corrcoef(x, y)[0, 1]) if x.std() > 0 and y.std() > 0 else 0.0
    for name in ("0", ".9", "cut"):
        b, cut, _ = LESSONS[name]
        w = K.worths(X[:n], a[:n], g[:n], q["nxt"][:n], live[:n], go, k, 1e-3, b, cut)
        Q = X[test] @ w.T
        done = Q[np.arange(len(test)), a[test]]
        A[name] = Q - Q.mean(1, keepdims=True)
        mine = done - Q.mean(1)
        out[name] = dict(a=corr(done, G[test]), b=corr(mine, rest), b2=-float(np.square(rest - mine).mean() / rest.var()))
    out["c"] = {name: corr(A["0"].ravel(), A[name].ravel()) for name in (".9", "cut")}
    return out


def all_lessons(ag, land, _):
    calls[0] += 1
    if calls[0] < 3:                                                        # only at 6,000 and 8,000 steps
        return None
    p, out = ag.adds, {}
    mine = {q: p.__dict__.get(q) for q in F.LINES}
    q = P.data(p)
    p.__dict__.pop("solve", None)                                           # gap.py leaves his old way of solving on him; with it every lesson would be the old one
    drawn = {name: lines(p, *v) for name, v in LESSONS.items()}
    X = q["X"]
    turned = [r - r.mean(0) for r in (drawn["0"]["R"], drawn["cut"]["R"])]                      # both lessons, each as loud as the other, added
    drawn["both"] = dict(drawn["0"], R=sum(r / np.sqrt(np.square(X @ r.T).mean()) for r in turned))
    for name, new in drawn.items():
        p.__dict__.update(new)
        out[name] = F.asked(ag, land)
        p.__dict__.update(mine)
    return dict(lessons=out, signals=signals(q, p.k))


F.other_lesson = all_lessons


def place(what, after, i):
    return OUT / what / after / f"{i}.json"


def job(j):
    what, after, i = j
    calls[0], p = 0, place(*j)
    r = F.live("copy", after, "own", i)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def run(jobs, workers, word):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    jobs, n, t = [j for j in jobs if not place(*j).exists()], 0, time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers, max_tasks_per_child=8) as ex:
        for q in as_completed([ex.submit(job, j) for j in jobs]):
            (j, sec), n = q.result(), n + 1
            if n % 12 == 0:
                print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
    print(word, flush=True)


score = lambda table: 100 / 12 * float(np.mean([g - b for g, b in table]))


def read(what, after):
    """for each Bob the mean of the exams at 6,000 and 8,000: {lesson: score}, and his signals"""
    out = {}
    for p in sorted((OUT / what / after).glob("*.json")):
        r = json.loads(p.read_text())
        e = [q for q in r["exams"] if q[0] >= 6_000]
        s = {n: score(e[0][2]["lessons"][n]) / 2 + score(e[1][2]["lessons"][n]) / 2 for n in e[0][2]["lessons"]}
        z = [q[2]["signals"] for q in e]
        sig = {(w, n): np.mean([x[n][w] - x["0"][w] for x in z]) for w in ("a", "b", "b2") for n in (".9", "cut")}
        sig.update({("c", n): np.mean([x["c"][n] for x in z]) for n in (".9", "cut")})
        out[int(p.stem)] = s, sig, [score(q[1]) for q in e]
    return out


def tell(what="try", worlds=("0", "4", "8", "dice")):
    D = {w: read(what, w) for w in worlds}
    D = {w: v for w, v in D.items() if v}
    names = list(next(iter(next(iter(D.values())).values()))[0])
    print("the good one first minus the bad one first, of 100 tries, from the very same moments of the old copy's lives (" + ", ".join(f"{w}: {len(v)} Bobs" for w, v in D.items()) + ")")
    for n in names:
        print(f"  {n:9s}" + "".join(f"{np.mean([s[n] for s, _, _ in v.values()]):+7.0f}" for v in D.values()) + f"   mean {np.mean([np.mean([s[n] for s, _, _ in v.values()]) for v in D.values()]):+.0f}")
    for other in ("cut", ".9"):
        print(f"which lesson is right here, 0 or {other}? of 100 lives (ties left out) the signal names the one that does better in his exam")
        truth = {w: [(np.sign(s[other] - s["0"]), sig) for s, sig, _ in v.values() if s[other] != s["0"]] for w, v in D.items()}
        print("     the longer one IS better in, of 100: " + ", ".join(f"{w} {100 * np.mean([t > 0 for t, _ in v]):.0f} (of {len(v)})" for w, v in truth.items()))
        for q in ("a", "b", "b2"):
            print(f"  {q:3s}" + ", ".join(f"{w} {100 * np.mean([np.sign(x[q, other]) == t for t, x in v]):.0f}" for w, v in truth.items()) + "   mean of the signal: " + ", ".join(f"{w} {np.mean([x[q, other] for _, x in v]):+.3f}" for w, v in truth.items()))
        x, t = np.array([z["c", other] for v in truth.values() for _, z in v]), np.array([q for v in truth.values() for q, _ in v])
        best = max(np.unique(x), key=lambda m: min(np.mean((x < m)[t > 0]), np.mean((x >= m)[t < 0])))
        print(f"  c  below {best:.3f} the longer one: " + ", ".join(f"{w} {100 * np.mean([(1 if z['c', other] < best else -1) == t for t, z in v]):.0f}" for w, v in truth.items()) + "   mean: " + ", ".join(f"{w} {np.mean([z['c', other] for _, z in v]):.3f}" for w, v in truth.items()))
    return D


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        calls[0] = 0
        r, was = F.live("copy", "4", "own", 66_000_000), json.loads((K.HERE.parents[1] / "output" / "late" / "copy" / "own_4" / "66000000.json").read_text())
        print("the very life lived before:", r["life"] == was["life"], "| the same answers:", [e[1] for e in r["exams"]] == [e[1] for e in was["exams"]],
              "| his own lesson drawn again gives his own answers:", all(e[2]["lessons"]["0"] == e[1] for e in r["exams"][-2:]), "| .9 as before:", all(e[2]["lessons"][".9"] == q[2] for e, q in zip(r["exams"][-2:], was["exams"][-2:])), f"| {r['seconds']:.0f} s")
        print({n: round(score(t)) for n, t in r["exams"][-1][2]["lessons"].items()}, r["exams"][-1][2]["signals"])
    elif a[0] == "try":
        run([("try", w, i) for i in range(66_000_000, 66_000_024) for w in ("0", "4", "8", "dice")], int(a[1]), "KNOWS DONE")
    elif a[0] == "tell":
        tell()
    elif a[0] == "ask":
        run([("ask", w, i) for i in range(66_000_100, 66_000_148) for w in ("0", "4")], int(a[1]), "KNOWS DONE")
    else:
        tell("ask", ("0", "4"))
