"""Look 38, for draft 2 of the worm exam: the same main Bob, but every Bob gets a world of his own (dial.py, by_dice): size of the room, how many foods, how far smells carry, home and other place each their own, and 3,000 to 9,000 steps away. Mixed smells.
  python look38.py run 6
  python look38.py show
The same 24 old Bobs (4096-4119). Arms: worm, his twin who stayed (as long), random moves. A look, not the exam.
What it is for: do the bars of draft 2 make sense in worlds that differ, and how far is he from them? These are the practice worlds from now on, so that he is not repaired for one single room.
GUESSES (26 Dec, 21:13, before the first life in these worlds)
  Balance at home before he leaves 45 (one room, look 37: 51), after 24 (31); kept against his twin 50% (55%); in the other place 38 (39).
  Alone, 30 of 40 rooms before and after: 4 of 24 (5). Good bites clearly more than random moves (95%)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import look36 as L
import look37
import worm as W
from dial import Dial, by_dice

OUT, SEEDS, ARMS, HOME_STAY = L.OUT.with_name("worm_look_dice"), range(4096, 4120), ("worm", "stayed", "random"), 6_000
file = lambda arm, seed: OUT / f"{arm}_{seed}.json"


class Life(look37.Life.__bases__[0]):                                        # the life of look 36, not look 37's, which puts its own world in
    def __init__(self, seed, arm):
        real, places = W.Worm, by_dice(seed)[0]
        W.Worm = lambda goods, ghost: Dial(seed, places, ghost=ghost)
        try:
            super().__init__(seed, arm)
        finally:
            W.Worm = real


def one(arm, seed):
    life, away, ex = Life(seed, arm), by_dice(seed)[1], {}
    home = life.go(W.HOME, HOME_STAY)[-2_000:]
    out = {"home": [1_000 * home[:, 2].mean(), 1_000 * home[:, 3].mean()], "away": away}
    if life.ag:
        ex["before"] = life.exam(W.HOME)
        life.go(W.AWAY if arm == "worm" else W.HOME, away)
        ex["after"], ex["other place"] = life.exam(W.HOME), life.exam(W.AWAY)
    p = file(arm, seed)
    p.with_suffix(".part").write_text(json.dumps(out | {"exams": ex}))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(a, s) for s in SEEDS for a in ARMS if not file(a, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
            f.result()
            if i % 12 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
    print("ALL DONE", flush=True)


def show():
    D = {a: [json.loads(file(a, s).read_text()) for s in SEEDS] for a in ARMS}
    e = lambda a, n: np.array([d["exams"][n] for d in D[a]], float)[..., 0]
    bal, right = lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1)), lambda x: (x == 1).sum(1)
    B, A, T, O = (bal(e(*k)) for k in (("worm", "before"), ("worm", "after"), ("stayed", "after"), ("worm", "other place")))
    print("24 old Bobs, a world of his own for each; balance, 100 = always the good food, 0 = guessing")
    for n, x in (("home, before he leaves", B), ("home, after living elsewhere", A), ("home, his twin who stayed", T), ("the other place", O)):
        print(f"  {n:32s}{L.interval(x)}")
    I = np.random.default_rng(0).integers(len(SEEDS), size=(10_000, len(SEEDS)))
    print(f"  kept, against his twin          {100 * A.mean() / T.mean():.0f}% [{', '.join(f'{100 * q:.0f}' for q in np.percentile(A[I].mean(1) / T[I].mean(1), [2.5, 97.5]))}]")
    food = np.array([[d["home"][0] for d in D[a]] for a in ("worm", "random")])
    print(f"  good bites of 1,000 steps: nose {food[0].mean():.0f}, random moves {food[1].mean():.0f}, difference {L.interval(food[0] - food[1])}")
    f = food[0] > food[1]
    for n in (27, 30):
        b, a, o = (right(e("worm", k)) >= n for k in ("before", "after", "other place"))
        print(f"  {n} of 40 rooms: before {b.sum()}, after {a.sum()}, both and more food than random moves {(f & b & a).sum()}, the other place too {(f & b & a & o).sum()} of {len(SEEDS)}")
    print("Bob by Bob: home (size, good, bad, smell) | steps away | before / after / his twin / other place")
    for i, s in enumerate(SEEDS):
        (h, _), away = by_dice(s)
        print(f"  {s} {str(h):24s} {away:5d}   {B[i]:4.0f} {A[i]:4.0f} {T[i]:4.0f} {O[i]:4.0f}")


if __name__ == "__main__":
    run(int(sys.argv[2])) if sys.argv[1] == "run" else show()
