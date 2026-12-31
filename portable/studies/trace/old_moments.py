"""Why did remembering his whole life make him worse in Snake? (design/portable_brain/old_moments_v1.md) Practice Bobs who have lived already (whole_memory.py); no new Bob, nothing stays with him.
His Snake school is lived again exactly as it was. At its end, with the eyes he has then, the same one-step lesson is drawn from other sets of his own moments, and each is asked in the same exam (the same 20 lives of Snake).
  last     the last 5,000            first    the first 5,000            all   every one
  1, 2, 3  5,000: the last ones, but a quarter, a half, three quarters of them replaced by his very first
  mixed    5,000 in stretches of 100 by dice from all, three draws         single  5,000 single ones by dice, three draws
  own      the lines he had himself; asked first and once more at the end (nothing may have stayed)
  python old_moments.py check | run workers [now|long] | show"""
import json
import sys
import time

import numpy as np
import whole_memory as W
from knows import lines

T, V, A = W.T, W.V, W.A
OUT, OWN, ENOUGH = T.K.HERE.parents[1] / "output" / "old_moments", 5_000, 7_500
SOLVE, WORTHS, hold = T.Reach.solve, T.K.worths, []


def sets(n, seed):
    """{name: which of his n moments}"""
    dice, at, out = np.random.default_rng([seed, 31]), np.arange(n), {}
    for name, k in (("last", 0), ("1", 1), ("2", 2), ("3", 3), ("first", 4)):
        old = OWN * k // 4
        out[name] = (at < old) | (at >= n - (OWN - old))
    out["all"] = at >= 0
    for d in range(3):
        blocks = dice.permutation(np.unique(at // 100))[:OWN // 100]
        out[f"mixed{d}"] = np.isin(at // 100, blocks)
        out[f"single{d}"] = np.isin(at, dice.permutation(n)[:OWN])
    return out


class Enough(Exception):
    pass


def noted(X, a, g, nxt, live, goes, k, h, *more):
    hold[:] = [h]
    return WORTHS(X, a, g, nxt, live, goes, k, h, *more)


def live(arm, i):
    import look44
    was, t0, r = look44.Bob.exam, time.time(), {"exam": {}, "hold": {}}

    def exam(self, seed, rooms):
        p, ask = self.ag.adds, lambda: [x[1] for x in was(self, seed, rooms)]
        mine = {q: p.__dict__.get(q) for q in W.F.LINES}
        r["n"], r["exam"]["own"] = int(p.n), ask()
        for name, on in sets(p.n, i).items():
            T.Reach.solve = lambda self, X, a, g, nxt, live, at: SOLVE(self, X[on[at]], a[on[at]], g[on[at]], nxt[on[at]], live[on[at]], at[on[at]])
            try:
                p_b = p.__dict__.get("b"), p.__dict__.get("cut")
                new = lines(p, 0.0, False, 1e-3)
                p.b, p.cut = p_b
            finally:
                T.Reach.solve = SOLVE
            r["hold"][name] = hold[0]
            p.__dict__.update(new)
            r["exam"][name] = ask()
            p.__dict__.update(mine)
        r["exam"]["own again"] = ask()
        raise Enough
    look44.Bob.exam, T.K.worths = exam, noted
    try:
        W.life("snake", arm, i)
    except Enough:
        pass
    finally:
        look44.Bob.exam, T.K.worths = was, WORTHS
    return dict(r, seconds=time.time() - t0)


place = lambda arm, i: OUT / arm / f"{i}.json"
before = lambda arm, i: json.loads(W.place("snake", arm, i).read_text())
who = lambda arm: [i for i in W.SNAKE[1] if before(arm, i)["kept"] >= ENOUGH]


def job(j):
    r, p = live(*j), place(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def show():
    for arm in ("now", "long"):
        ids = [i for i in who(arm) if place(arm, i).exists()] if W.OUT.exists() else []
        if not ids:
            continue
        R = [json.loads(place(arm, i).read_text()) for i in ids]
        same = sum(r["exam"]["own"] == [x[1] for x in before(arm, i)["exam"]] == r["exam"]["own again"] for r, i in zip(R, ids))
        x = {n: np.array([np.mean(r["exam"][n]) for r in R]) for n in R[0]["exam"]}
        for n in ("mixed", "single"):
            x[n] = np.mean([x.pop(f"{n}{d}") for d in range(3)], 0)
        print(f"lives of {arm}: {len(ids)} Bobs with {ENOUGH:,} moments or more (mean {np.mean([r['n'] for r in R]):.0f}); the very lives of before, and nothing stayed: {same}")
        print("  apples a life: " + "; ".join(f"{n} {v.mean():.1f}" for n, v in x.items() if n != "own again"))
        print("  held tighter than usual, of 100: " + "; ".join(f"{n} {100 * np.mean([r['hold'][n] > 1.5e-3 for r in R]):.0f}" for n in R[0]["hold"]))
        steps = np.array([x[n] for n in ("last", "1", "2", "3", "first")])
        slope = ((np.arange(5) - 2)[:, None] * steps).sum(0) / 10
        for name, d in (("S1 all minus last", x["all"] - x["last"]), ("S2 first minus last", x["first"] - x["last"]), ("S3 mixed minus all", x["mixed"] - x["all"]), ("S4 for each quarter replaced", slope), ("told: single minus mixed", x["single"] - x["mixed"]), ("told: last minus own", x["last"] - x["own"])):
            h = 2.0 * d.std(ddof=1) / len(d) ** .5
            print(f"  {name}: {d.mean():+.2f} [{d.mean() - h:+.2f}, {d.mean() + h:+.2f}]" + (" BELOW 0" if d.mean() + h < 0 else " above 0" if d.mean() - h > 0 else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for arm in ("now", "long"):
            r, x = live(arm, 31_000_003), W.life("snake", arm, 31_000_003)
            print(arm, "the very exam of his own life:", r["exam"]["own"] == [q[1] for q in x["exam"]], "| nothing stays:", r["exam"]["own"] == r["exam"]["own again"], "| moments", r["n"], {n: int(s.sum()) for n, s in sets(r["n"], 31_000_003).items()}, "| sorts of answers", len({tuple(q) for q in r["exam"].values()}), f"| {r['seconds']:.0f} s", flush=True)
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        jobs = [(w, i) for w in (a[2:] or ["now", "long"]) for i in who(w) if not place(w, i).exists()]
        t = time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=6) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 8 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("MEMORY DONE", flush=True)
    else:
        show()
