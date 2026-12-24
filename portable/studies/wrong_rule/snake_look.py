"""Look 10 (24 Dec 2026): the fly's cells in the bigger worlds of the forgetting test: 40 lives of Snake, an exam, at least 15,000 steps of Button World, the same exam, 10 lives of Snake. Practice Bobs only (1908-1931). Not a test, no rule. The locked plan of the forgetting test is not changed.
  python snake_look.py check      this engine without cells = the practice life of 23 Dec, bit for bit
  python snake_look.py run 6      today, small, big, new as in that plan, and today + fly, small + fly
  python snake_look.py show"""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import mixing as M

sys.path.insert(0, str(M.X.HERE.parent / "forgetting_cure"))
import run_cure as Q  # noqa: E402

OUT = M.X.HERE.parents[1] / "output" / "wrong_rule" / "snake"
Q.ARMS.update({"today_fly": "today", "small_fly": "small"})
ARMS, SEEDS = ("today", "today_fly", "small", "small_fly", "big", "new"), range(1908, 1932)


def one(a):
    arm, seed = a
    M.KIND["now"] = M.KINDS["fly" if arm.endswith("fly") else "today"]
    Q.run(arm, seed, OUT, M.Bob if arm.endswith("fly") else M.Plain)
    return a


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "check":
        M.KIND["now"] = M.KINDS["today"]
        for make in (M.Plain, M.Bob):
            p = OUT / "check"
            Q.path(p, "today", 1900).unlink(missing_ok=True)
            Q.run("today", 1900, p, make)
            print(make.__name__, "the same life as on 23 Dec:", Q.same(Q.path(p, "today", 1900), Q.path(Q.OUT.with_name("forgetting_cure_practice"), "today", 1900)))
    elif what == "run":
        with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=20) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, (a, s)) for s in SEEDS for a in ARMS]), 1):
                f.result()
                if i % 24 == 0:
                    print(i, "of", len(SEEDS) * len(ARMS), flush=True)
    else:
        show, iv = M.X.H.show, M.X.H.interval
        ap = lambda L, p: L[L[:, 0] == p][:, 4].mean()
        D = {a: [np.load(Q.path(OUT, a, s))["lives"] for s in SEEDS] for a in ARMS}
        T = {a: np.array([[L[(L[:, 0] == 0) & (L[:, 1] >= 30)][:, 4].mean(), ap(L, 1), ap(L, 3), ap(L, 4), 100 * (L[L[:, 0] == 2][:, 3] == 0).mean()] for L in D[a]]) for a in ARMS}
        print(f"{len(SEEDS)} practice Bobs\n{'':34s}" + "".join(f"{a:22s}" for a in ARMS))
        for j, n in enumerate(("apples, last 10 lives of school", "apples, exam after school", "apples, exam after the trip", "apples, 10 lives at home again", "Button World, lives survived, %")):
            print(f"{n:34s}" + "".join(f"{show(iv(T[a][:, j])):22s}" for a in ARMS))
        g = np.random.default_rng(0).integers(0, len(SEEDS), (10_000, len(SEEDS)))
        for a in ARMS:
            k = 100 * T[a][:, 2][g].sum(1) / T[a][:, 1][g].sum(1)
            print(f"{a:12s} keeps {100 * T[a][:, 2].sum() / T[a][:, 1].sum():.0f}% of his school apples [{np.percentile(k, 2.5):.0f}, {np.percentile(k, 97.5):.0f}]")
