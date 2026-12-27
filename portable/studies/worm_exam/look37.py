"""Look 37, for the draft of the worm exam: the same as look 36, but the smells are mixed, as in nature.
  python look37.py run 6
  python look37.py show
In look 36 every smell had a number of its own: "this number is bad" was all he had to learn. Real noses are not like that: one smell wakes many kinds of receptors, and different smells wake the same ones.
Here he has six kinds of receptors at each side of his nose (12 numbers, and touch). Each of the four smells is a mixture over all six, by dice, Bob by Bob, all equally strong. So the good and the bad smell at home look alike to him, and the smells of the other place wake the same receptors as those of home: learning there can spoil what he knows.
The same 24 old Bobs, rooms, foods and dice as in look 36.
GUESSES (26 Dec, 20:46, before the first life in this world)
  Balance at home after 6,000 steps: 45 (look 36: 80). After 6,000 steps in the other place: 15 (61). The twin who stayed: 55 (83). Clearly above 0 when he comes home: 65%.
  He still eats clearly more by his nose than with the ghost nose (90%)."""
import os
import sys

import numpy as np

import look36 as L
import worm as W

KINDS = 6
L.OUT, L.ARMS = L.OUT.with_name("worm_look_mixed"), ("worm", "stayed", "stranger", "ghost", "random")


class Mixed(W.Worm):
    n_senses = 2 * KINDS + 1

    def __init__(self, seed, **k):
        p = np.random.default_rng([seed, 41]).random((4, KINDS))
        self.pattern = p / np.sqrt((p ** 2).sum(1, keepdims=True))
        super().__init__(W.goods(seed), **k)

    def smells(self):
        return (super().smells().reshape(2, 4) @ self.pattern).ravel()


class Life(L.Life):
    def __init__(self, seed, arm):
        real = W.Worm
        W.Worm = lambda goods, ghost: Mixed(seed, ghost=ghost)
        try:
            super().__init__(seed, arm)
        finally:
            W.Worm = real


L.Life = Life


def one(arm, seed):
    L.one(arm, seed)
    with open(L.file(arm, seed), "r+b") as f:                               # really on the disk, also if the power goes
        os.fsync(f.fileno())


if __name__ == "__main__":
    P = [Mixed(s).pattern for s in L.SEEDS]
    if sys.argv[1] == "run":
        import time
        from concurrent.futures import ProcessPoolExecutor, as_completed
        L.OUT.mkdir(parents=True, exist_ok=True)
        jobs, t = [(a, s) for s in L.SEEDS for a in L.ARMS if not L.file(a, s).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                f.result()
                if i % 24 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.1f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        L.show()
        print("how alike (1 = the same): the good and the bad smell of home", np.mean([p[0] @ p[1] for p in P]).round(2), "| home smells and those of the other place", np.mean([(p[:2] @ p[2:].T).mean() for p in P]).round(2))
