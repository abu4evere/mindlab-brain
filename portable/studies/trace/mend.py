"""Does a wrong lesson get mended by living by it, and better so than by moments lived by another lesson? (design/portable_brain/mend_v1.md; the test is ChatGPT's and DeepSeek's, 31 December 2026) PRACTICE BOBS ONLY, never counted.
New practice Bobs, the copy as he is, go through the Snake school. At its end (7,500 moments or more) his eyes are held still and two lessons are drawn from his own moments:
  good   from his last 5,000
  bad    the same, but a quarter of them replaced by his very first (the worst lesson of old_moments_v1.md)
He lives 2,500 more steps of Snake by the good one, and, from the same point and in the same lives, 2,500 by the bad one. Then each lesson is drawn once more with the one or the other new moments added, and all are asked in the same 20 lives.
  python mend.py check | run workers | show"""
import json
import sys
import time

import numpy as np
import whole_memory as W
from knows import lines

T, V = W.T, W.V
OUT, OWN, ENOUGH, MORE = T.K.HERE.parents[1] / "output" / "mend", 5_000, 7_500, 2_500
BOBS, SOLVE = range(65_001_016, 65_001_136), T.Reach.solve


def base(n):
    at = np.arange(n)
    return {"good": at >= n - OWN, "bad": (at < OWN // 4) | (at >= n - (OWN - OWN // 4))}


def drawn(p, on):
    """The one-step lesson from the moments `on`, seen with the eyes he has now; he keeps his own."""
    T.Reach.solve = lambda self, X, a, g, nxt, live, at: SOLVE(self, X[on[at]], a[on[at]], g[on[at]], nxt[on[at]], live[on[at]], at[on[at]])
    b = p.__dict__.get("b"), p.__dict__.get("cut")
    try:
        return lines(p, 0.0, False, 1e-3)
    finally:
        T.Reach.solve, (p.b, p.cut) = SOLVE, b


def live(i):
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
            p.__dict__.update(by)
            p.learn_, p.lay = lambda *a: None, lambda: None
            try:
                was(self, seed, [one(k) for k in range(600)])
            finally:
                p.learn_ = learn
                del p.lay
                p.__dict__.update(mine)
            assert p.n == n + MORE
            return seen
        sets = base(n)
        first = {name: drawn(p, on) for name, on in sets.items()}
        ask("own")
        for name, new in first.items():
            ask(name, new)
        for by in ("good", "bad"):
            r["new"][by] = lived(first[by])
            for name, on in sets.items():
                ask(f"{name} + lived by the {by}", drawn(p, np.r_[on, np.ones(MORE, bool)]))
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
    for by in ("good", "bad"):
        print(f"the 2,500 steps lived by the {by} one: {np.mean([len(r['new'][by]) for r in R]):.1f} lives, {np.mean([sum(e[1] in ('wall', 'self') for e in r['new'][by]) for r in R]):.1f} ended at a wall or at himself, {np.mean([sum(e[0] for e in r['new'][by]) for r in R]):.1f} apples")
    bb, bg, gg, gb = (x[f"{a} + lived by the {b}"] for a, b in (("bad", "bad"), ("bad", "good"), ("good", "good"), ("good", "bad")))
    for name, d in (("M1 bad: after living by it minus before", bb - x["bad"]), ("M2 bad: mended by its own moments minus by the good one's", bb - bg), ("M3 own moments minus the other's, both lessons together", (bb - bg) + (gg - gb)),
                    ("told: good minus bad before", x["good"] - x["bad"]), ("told: bad, by the good one's moments minus before", bg - x["bad"]), ("told: good, by its own minus by the bad one's", gg - gb), ("told: good, by its own minus before", gg - x["good"])):
        h = 2.0 * d.std(ddof=1) / len(d) ** .5
        print(f"  {name}: {d.mean():+.2f} [{d.mean() - h:+.2f}, {d.mean() + h:+.2f}]" + (" ABOVE 0" if d.mean() - h > 0 else " below 0" if d.mean() + h < 0 else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        r = live(31_000_003)
        print("moments", r["n"], {k: int(v.sum()) for k, v in base(r["n"]).items()}, "| nothing stays:", r["exam"]["own"] == r["exam"]["own again"], "| sorts of answers", len({tuple(q) for q in r["exam"].values()}), "of", len(r["exam"]), "| new lives", {k: len(v) for k, v in r["new"].items()}, f"| {r['seconds']:.0f} s")
        s = live(31_000_003)
        print("the same twice:", s["exam"] == r["exam"] and s["new"] == r["new"])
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
