"""If plants of one kind sicken when they stand close, do the bad ones come back? Walkers written by us, no Bob; a sum to think with, no change of the land (design/portable_brain/roundtable_gardener_2026-12-28.md).
Two of the council named it: a plant suffers from others of its own kind near it (Janzen-Connell in ecology). Then the good plants that eaters spread would suffer most, and the rare bad ones least.
  python sickness.py 2 4 12000        workers, lands, steps
  sick s: every plant loses, besides its one step of life, s more for each plant of its own kind within two cells. It knows nothing about good or bad, eaters or gardens.
Walkers: the wanderer of people.py (his nose knows what is good), eight first ones, children as in the growing land, 31 x 31.
GUESSES (28 Dec, 14:46, before the first run): without sickness bad plants fall from 50 to under 15 of 100 plants (80%). With 1.0 they stay above 25 (55%). Fewer bodies with sickness (75%). In no land do the bad ones win and the people dies out because of it (70%)."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).parent)]
from portable.worlds.growing import Ground, More  # noqa: E402
from walkers import nose  # noqa: E402

SICK = (0.0, .3, 1.0, 3.0)


class Sick(Ground):
    sick, _own = 0.0, None

    def _pass(self):
        if self.sick:
            extra = np.zeros(self.kind.shape)
            for k in (0, 1):
                a = np.pad((self.kind == k).astype(float), 2)
                near = sum(a[2 + i:a.shape[0] - 2 + i, 2 + j:a.shape[1] - 2 + j] for i in range(-2, 3) for j in range(-2, 3)) - 1
                extra += (self.kind == k) * near
            self._own = extra * self.sick + (0 if self._own is None else self._own)
            whole = np.floor(self._own)
            self._own -= whole
            self.left -= whole.astype(int)
        super()._pass()


def live(job):
    seed, sick, steps = job
    land, dice, out = Sick(seed, 8, More()), np.random.default_rng([seed, 9]), []
    land.sick = sick
    good = 0
    for t in range(steps):
        if not land.bodies:
            break
        land.step([nose(b, dice) for b in land.bodies])
        good += sum(b.ate == 1 for b in land.bodies)
        if (t + 1) % (steps // 6) == 0:
            on = land.kind >= 0
            out.append((100 * (land.kind[on] != land.good).mean(), 100 * on.mean(), len(land.bodies)))
    return out + [(np.nan, np.nan, 0)] * (6 - len(out)), max([b.generation for b in land.bodies], default=0)


if __name__ == "__main__":
    t, w, n, steps = time.time(), *map(int, sys.argv[1:4])
    jobs = [(s, k, steps) for k in SICK for s in range(300, 300 + n)]
    print(f"{n} lands, {steps} steps\n{'sick':>5s}{'bad plants, % of all, six times':>40s}{'plants of 100 cells':>32s}{'bodies':>28s}{'died out':>10s}")
    with ProcessPoolExecutor(w) as ex:
        R = list(ex.map(live, jobs))
    for i, k in enumerate(SICK):
        X = np.array([r[0] for r in R[i * n:(i + 1) * n]])
        m = np.nanmean(X, 0)
        print(f"{k:5.1f}{' '.join(f'{v:4.0f}' for v in m[:, 0]):>40s}{' '.join(f'{v:4.0f}' for v in m[:, 1]):>32s}{' '.join(f'{v:3.0f}' for v in m[:, 2]):>28s}{(X[:, -1, 2] == 0).sum():10d}   bad at the end, land by land {np.round(X[:, -1, 0]).tolist()}")
    print(f"{time.time() - t:.0f} s")
