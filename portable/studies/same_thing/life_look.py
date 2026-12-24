"""Look 5 (24 Dec 2026): the exam says he chooses better behind other walls when unused wires fade. Does he LIVE better there? Old numbers only. Not a test, no rule.   python life_look.py 6
Same foods, same rule, other walls, 1,000 steps, learning on. Counted: his own need (mean hunger, 0 full to 1 dead), lives that end in hunger, bites, bumps into a wall."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import same_test as S

ARMS, WIN = ("today", "fades", "both", "newborn", "random moves", "today, stays at home"), (100, 300, 1_000)


def bob(seed):
    out = []
    for arm in ARMS:
        L = S.Life(seed, "fades" if arm == "fades" else "today")
        if arm not in ("newborn", "random moves"):
            L.go((0, 2) if arm == "both" else (0,), 0, S.GROW)
        w, ag, rows, step = L.world, L.ag, [], L.world.step
        if arm == "random moves":
            g = np.random.default_rng([seed, 98])
            ag.act, ag.learn = lambda o: int(g.integers(3)), lambda o, a, x: None

        def watch(a):
            at = w.at
            x = step(a)
            rows.append((w.hunger, x.done and w.hunger >= 1 - 1e-9, w.ate >= 0 and w.ate == w.good, w.ate >= 0 and w.ate != w.good, w.at == at))
            return x
        w.step = watch
        L.go((0,) if arm == "today, stays at home" else (2,), 1, 1_000)
        out.append(np.array(rows, float))
    return np.array(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(bob, range(4000, 4048))))  # Bob, arm, step, what
    show, iv = S.H.show, S.H.interval
    print(f"{len(X)} old Bobs (4000-4047), behind the other walls, same rule")
    for q, name, f in ((0, "mean hunger, in hundredths (less is better)", lambda v: 100 * v.mean(-1)), (1, "lives that ended in hunger", lambda v: v.sum(-1)), (2, "good bites", lambda v: v.sum(-1)), (3, "bad bites", lambda v: v.sum(-1)), (4, "steps in which he stood still at a wall, per 100", lambda v: 100 * v.mean(-1))):
        print(name)
        for i, a in enumerate(ARMS):
            print(f"   {a:24s}" + "".join(f"{f'first {t}: ' + show(iv(f(X[:, i, :t, q]))):36s}" for t in WIN))
        for i in (1, 2):
            print(f"   {ARMS[i] + ' minus today':24s}" + "".join(f"{f'first {t}: ' + show(iv(f(X[:, i, :t, q]) - f(X[:, 0, :t, q]))):36s}" for t in WIN))
