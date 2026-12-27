"""Look 64: which of our Bobs does best in Crafter? Asked by the creator on 27 Dec 2026 ("i want to test inside crafter our Bob versions to see which one will do the best"). Plan: design/portable_brain/crafter_looks_v1.md
  python live.py try                         a practice Bob of every kind, 2,000 steps: does it run, how fast
  python live.py run 6 4120 4144 [steps]     24 old Bobs of every kind; 30,000 steps each
  python live.py show 4120 4144
Everybody meets the same worlds in the same order (Bob by Bob); what moves in them goes by the same dice as long as the Bobs do the same."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "one_bob")]
import one  # noqa: E402  (first: threads, paths, and the arm "told")
import crafter_body as B  # noqa: E402
from one import N  # noqa: E402
from portable.body import check_obs  # noqa: E402
from portable.config import before_here  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402

OUT, STEPS, WORLDS, BLOCK = HERE.parents[1] / "output" / "crafter_bob", 30_000, 400, 5_000
ARMS = {"old main Bob": "the main Bob until 26 Dec", "main Bob": "now", "worm Bob": "soft big long", "one Bob": "told", "random": "random moves"}
file = lambda arm, seed: OUT / arm.replace(" ", "_") / f"{seed}.json"


def born(arm, seed):
    return None if arm == "random" else FastAgent(before_here(), np.random.default_rng(seed)) if arm == "old main Bob" else N.born(ARMS[arm], seed)


def one_life(arm, seed, steps=STEPS):
    """Steps lived in a row, life after life. For every step: the three needs, health, the move, whether something ended; for every life: how long, how it ended, what was achieved."""
    t, ag, w, dice, which = time.time(), born(arm, seed), B.CrafterBody(), np.random.default_rng([seed, 99]), np.random.default_rng([seed, 88])
    if ag:
        ag.attach(w)
    rows, lives, k = np.zeros((steps, 5), np.float32), [], 0
    while k < steps:
        start, o = k, check_obs(w.reset((int(which.integers(WORLDS)), int(which.integers(2 ** 31)))), w)
        while not o.done and k < steps:
            a = ag.act(o) if ag else int(dice.integers(w.n_actions))
            x = check_obs(w.step(a), w)
            if ag:
                ag.learn(o, a, x)
            rows[k] = [*(np.array([9 - w.p.inventory[q] for q in ("food", "drink", "energy")]) / 9), w.p.inventory["health"], a]
            o, k = x, k + 1
        lives.append([start, k, w.why or "still alive", w.achieved()])
    q = rows.reshape(-1, min(BLOCK, steps), 5)
    return {"lives": lives, "needs": (100 * q[..., :3].mean(1)).round(2).tolist(), "health": q[..., 3].mean(1).round(3).tolist(), "moves": [np.bincount(b.astype(int), minlength=17).tolist() for b in q[..., 4]], "seconds": time.time() - t}


def job(j):
    arm, seed, steps = j
    p = file(arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    r = one_life(arm, seed, steps)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)


def points(A):
    """Crafter's own score, in %: the middle, on a log scale, of how often each of the 22 things was done in a life."""
    return 100 * (np.exp(np.log(1 + 100 * A).mean(-1)) - 1) / 100


def show(S):
    D = {a: [json.loads(file(a, s).read_text()) for s in S] for a in ARMS if all(file(a, s).exists() for s in S)}
    I = np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))
    last = max(l[1] for l in D["random"][0]["lives"])
    print(f"{len(S)} old Bobs ({S[0]}-{S[-1]}), {last} steps each; 95% interval over Bobs; in brackets: minus random moves (+ clearly better, ! clearly worse)")
    def table(title, f, good, fmt="{:.1f}"):
        X = {a: np.array([f(d) for d in D[a]], float) for a in D}
        row = f"{title:44s}"
        for a in D:
            d = X[a] - X["random"]
            lo, hi = np.percentile(d[I].mean(1), [2.5, 97.5])
            mark = "" if a == "random" else (" (" + "{:+.1f} [{:+.1f}, {:+.1f}]".format(d.mean(), lo, hi) + ")" + ("+" if (lo > 0 if good > 0 else hi < 0) else "!" if (hi < 0 if good > 0 else lo > 0) else " "))
            row += (fmt.format(X[a].mean()) + mark).rjust(32)
        print(row)
    print(f"{'':44s}" + "".join(f"{a:>32s}" for a in D))
    half = last - last // 3
    def long(d, a, b):                                                      # steps lived in the window for every death in it
        n = sum(1 for l in d["lives"] if l[2] == "dead" and a < l[1] <= b)
        return (b - a) / max(n, 1)
    table("steps for every death, first third", lambda d: long(d, 0, last // 3), 1)
    table("steps for every death, LAST third", lambda d: long(d, half, last), 1)
    X = {a: np.array([long(d, half, last) for d in D[a]], float) for a in D}
    print("  who lives longer, last third, every pair (row minus column, 95% interval; * clear)")
    for a in sorted(D, key=lambda q: -X[q].mean()):
        row = f"  {a:14s}{X[a].mean():6.0f}"
        for b in D:
            lo, hi = np.percentile((X[a] - X[b])[I].mean(1), [2.5, 97.5])
            row += (f"{'-':>28s}" if a == b else f"{(X[a] - X[b]).mean():+.0f} [{lo:+.0f}, {hi:+.0f}]{'*' if lo > 0 or hi < 0 else ' '}".rjust(28))
        print(row)
    print(" " * 22 + "".join(f"{b:>28s}" for b in D))
    for i, n in enumerate(("hunger", "thirst", "tiredness")):
        table(f"{n}, last third (0 fine, 100 worst)", lambda d: np.array(d["needs"])[-len(d["needs"]) // 3:, i].mean(), -1)
    for i, n in enumerate(B.ACHIEVEMENTS):
        X = {a: np.mean([np.mean([l[3][i] for l in d["lives"]]) for d in D[a]]) for a in D}
        if max(X.values()) >= .005:
            print(f"  did it in % of his lives: {n:18s}" + "".join(f"{100 * X[a]:32.1f}" for a in D))
    J = np.random.default_rng(1).integers(len(S), size=(2_000, len(S)))
    print("Crafter's score, %, all lives (he never sees it)")
    for a in D:
        c, n = np.array([np.sum([l[3] for l in d["lives"]], 0) for d in D[a]], float), np.array([len(d["lives"]) for d in D[a]], float)
        b = [points(c[j].sum(0) / n[j].sum()) for j in J]
        print(f"  {a:14s}{points(c.sum(0) / n.sum()):6.2f} [{np.percentile(b, 2.5):.2f}, {np.percentile(b, 97.5):.2f}]   lives {int(n.sum())}")


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "try":
        WORLDS = len(list(B.WORLDS.glob("?.npz")))
        for arm in ARMS:
            r = one_life(arm, 1900, 2_000)
            L = [l[1] - l[0] for l in r["lives"]]
            print(f"{arm:14s}{r['seconds'] * 500:7.0f} us a step; lives {len(L)}, mean {np.mean(L):.0f} steps; needs {r['needs'][0]}; most used moves {np.argsort(r['moves'][0])[::-1][:4].tolist()}", flush=True)
    elif sys.argv[1] == "run":
        steps = int(a[3]) if len(a) > 3 else STEPS
        jobs, t = [(q, s, steps) for s in range(int(a[1]), int(a[2])) for q in ARMS if not file(q, s).exists()], time.time()
        print(len(jobs), "Bobs to go", flush=True)
        with ProcessPoolExecutor(int(a[0])) as ex:
            for i, _ in enumerate(ex.map(job, jobs), 1):
                if i % 10 == 0:
                    print(time.strftime("%H:%M:%S"), i, "done", f"{(time.time() - t) / 60:.0f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show(range(int(a[0]), int(a[1])))
