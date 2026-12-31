"""Is his own YOUNG lesson, a mistake nobody made for him, mended by living by it, and better so than by moments his grown-up lesson lived? (design/portable_brain/young_v1.md) PRACTICE BOBS ONLY, never counted.
As mend.py, on new Bobs, with two changes:
  young  the lesson of his very first 2,500 moments, nothing mixed (in mend.py the bad lesson was mixed by me)
  small  the lesson of his last 2,500, as many as the young one (ChatGPT, Gemini); it is asked beside, the grown-up steps are lived by `good`, his last 5,000
  dice   2,500 steps of moves thrown by dice, in the same new lives (DeepSeek)
  half   young, with 1,250 moments lived by the young lesson and 1,250 lived by the grown-up one: some shown, some tried
  python young.py check | run workers | show"""
import json
import sys
import time

import numpy as np
import whole_memory as W
from knows import lines

T, V = W.T, W.V
OUT, OWN, ENOUGH, MORE, FIRST = T.K.HERE.parents[1] / "output" / "young_dice", 5_000, 7_500, 2_500, 2_500
BOBS, SOLVE = range(65_001_136, 65_001_256), T.Reach.solve


def base(n):
    at = np.arange(n)
    return {"good": at >= n - OWN, "small": at >= n - FIRST, "young": at < FIRST}


def drawn(p, on):
    """The one-step lesson from the moments `on`, seen with the eyes he has now; he keeps his own."""
    T.Reach.solve = lambda self, X, a, g, nxt, live, at: SOLVE(self, X[on[at]], a[on[at]], g[on[at]], nxt[on[at]], live[on[at]], at[on[at]])
    b = p.__dict__.get("b"), p.__dict__.get("cut")
    try:
        return lines(p, 0.0, False, 1e-3)
    finally:
        T.Reach.solve, (p.b, p.cut) = SOLVE, b


def live(i, order=("good", "young", "dice")):
    import look44
    from portable.body import check_obs
    from portable.worlds.snake import SnakeWorld
    was, t0, r = look44.Bob.exam, time.time(), {"exam": {}, "new": {}}

    def exam(self, seed, rooms):
        p, ag, w = self.ag.adds, self.ag, SnakeWorld(life=600)
        n = r["n"] = int(p.n)
        if n < ENOUGH:
            raise Enough
        mine = {q: p.__dict__.get(q) for q in W.F.LINES}

        def ask(name, new=None):
            p.__dict__.update(new or mine)
            r["exam"][name] = [x[1] for x in was(self, seed, rooms)]
            p.__dict__.update(mine)

        def lived(by):
            """2,500 steps by this lesson, eyes and lesson held still, every life with an empty head as in the exam; only the moments are written down, after his n."""
            learn, seen = p.learn_, []

            def one(k):
                def f():
                    if p.n >= n + MORE:
                        return
                    p.last, p.fresh, o, x = None, True, check_obs(w.reset(seed * 1_000_000 + 700 + k), w), None
                    while not o.done and p.n < n + MORE:
                        a = ag.act(o)
                        x = check_obs(w.step(a), w)
                        p.learn(o, a, x)
                        o = x
                    seen.append([w.apples_eaten, w.death_reason or "clock"])
                return f
            p.__dict__.update(by or mine)
            p.learn_, p.lay = lambda *a: None, lambda: None
            if by is None:
                own, toss = ag.plan_fn, np.random.default_rng([seed, 79])   # not p.plan: the brain holds its own handle on it (see the note in young_v1.md, "The dice were not dice")
                ag.plan_fn = lambda z, k, *a: (own(z, k, *a), (int(toss.integers(k)), 0))[1]
            try:
                was(self, seed, [one(k) for k in range(600)])
            finally:
                p.learn_ = learn
                del p.lay
                if by is None:
                    ag.plan_fn = own
                p.__dict__.update(mine)
            assert p.n == n + MORE
            return seen
        sets = base(n)
        first, rows, big = {name: drawn(p, on) for name, on in sets.items()}, {}, [q for q, v in p.__dict__.items() if isinstance(v, np.ndarray) and len(v) == 2 * W.KEEP]
        ask("own")
        for name, new in first.items():
            ask(name, new)
        for by in order:
            r["new"][by] = lived(first.get(by))
            for name, on in sets.items():
                ask(f"{name} + lived by the {by}", drawn(p, np.r_[on, np.ones(MORE, bool)]))
            rows[by] = {q: p.__dict__[q][n:n + MORE].copy() for q in big}
            p.n = n
        for q in big:
            p.__dict__[q][n:n + MORE] = np.concatenate([rows["young"][q][:MORE // 2], rows["good"][q][:MORE // 2]])
        p.n, r["big"] = n + MORE, "".join(sorted(big))
        ask("young + half and half", drawn(p, np.r_[sets["young"], np.ones(MORE, bool)]))
        p.n = n
        ask("own again")
        raise Enough
    look44.Bob.exam = exam
    try:
        W.life("snake", "now", i)
    except Enough:
        pass
    finally:
        look44.Bob.exam = was
    return dict(r, seconds=time.time() - t0)


class Enough(Exception):
    pass


place = lambda i: OUT / f"{i}.json"


def job(i):
    r, p = live(i), place(i)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return i, r["seconds"]


def show():
    every = [json.loads(place(i).read_text()) for i in BOBS if place(i).exists()]
    R = [r for r in every if r["exam"]]
    x = {n: np.array([np.mean(r["exam"][n]) for r in R]) for n in R[0]["exam"]}
    print(f"{len(every)} Bobs, {len(R)} with {ENOUGH:,} moments or more; nothing stayed with {sum(r['exam']['own'] == r['exam']['own again'] for r in R)}")
    print("apples a life: " + "; ".join(f"{n} {v.mean():.1f}" for n, v in x.items() if n != "own again"))
    for by in ("good", "young", "dice"):
        print(f"the 2,500 steps lived by the {by} one: {np.mean([len(r['new'][by]) for r in R]):.1f} lives, {np.mean([sum(e[1] in ('wall', 'self') for e in r['new'][by]) for r in R]):.1f} ended at a wall or at himself, {np.mean([sum(e[0] for e in r['new'][by]) for r in R]):.1f} apples")
    yy, yg, gg, gy, yh = (x[f"{a} + {b}"] for a, b in (("young", "lived by the young"), ("young", "lived by the good"), ("good", "lived by the good"), ("good", "lived by the young"), ("young", "half and half")))
    for name, d in (("Y1 young: after living by it minus before", yy - x["young"]), ("Y2 young: mended by its own moments minus by the grown-up's", yy - yg), ("Y3 own moments minus the other's, both lessons together", (yy - yg) + (gg - gy)), ("Y4 young: half shown and half tried minus all shown", yh - yg),
                    ("Y0 good minus young before", x["good"] - x["young"]), ("told: the small grown-up one (2,500): by the grown-up's moments minus by the young one's", x["small + lived by the good"] - x["small + lived by the young"]), ("told: half shown and half tried minus all tried", yh - yy), ("told: young, by the grown-up's moments minus before", yg - x["young"]), ("told: young, by its own moments minus by moves thrown by dice", yy - x["young + lived by the dice"]), ("told: young, by the grown-up's minus by moves thrown by dice", yg - x["young + lived by the dice"]), ("told: good, by its own minus by the young one's", gg - gy), ("told: good minus young after living by it", x["good"] - yy)):
        h = 2.0 * d.std(ddof=1) / len(d) ** .5
        print(f"  {name}: {d.mean():+.2f} [{d.mean() - h:+.2f}, {d.mean() + h:+.2f}]" + (" ABOVE 0" if d.mean() - h > 0 else " below 0" if d.mean() + h < 0 else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        r = live(31_000_003)
        print("moments", r["n"], {k: int(v.sum()) for k, v in base(r["n"]).items()}, "| nothing stays:", r["exam"]["own"] == r["exam"]["own again"], "| sorts of answers", len({tuple(q) for q in r["exam"].values()}), "of", len(r["exam"]), "| apples", {k: sum(e[0] for e in v) for k, v in r["new"].items() if k == "dice"}, "| new lives", {k: len(v) for k, v in r["new"].items()}, "| what is kept of a moment:", r["big"], sorted(k for k in r["exam"]), f"| {r['seconds']:.0f} s")
        s = live(31_000_003, ("dice", "young", "good"))
        print("the same when they are lived in the other order:", s["exam"] == r["exam"] and s["new"] == r["new"])
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        jobs, t = [i for i in BOBS if not place(i).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=6) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 8 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("MEMORY DONE", flush=True)
    else:
        show()
