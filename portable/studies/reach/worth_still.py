"""Does the check in worth.py see places when there are any? The same bodies on the same paths, but the smells of a land that stands still: every plant of the first day always ripe, the four stones, nobody else about."""
import sys
import numpy as np
import worth
from reach import growing, long, slope, More, replace, DIR

seed = int(sys.argv[1])
land = long.QuickGround(seed, 0, replace(More(), size=slope.SIZE, most=slope.MOST))
P = np.argwhere(land.kind >= 0)
K = land.pattern[land.kind[P[:, 0], P[:, 1]]]
S, KS = np.vstack([P, land.stones]), np.vstack([K, land.stone_smell])
R = {}
for n, v in np.load(worth.OUT / f"worth_{seed}.npz").items():
    v = v.astype(float).copy()
    f = DIR[v[:, 3].astype(int)]
    for side, sg in enumerate((-1, 1)):
        y, x = v[:, 1] + .5 * f[:, 0] + sg * .5 * f[:, 1], v[:, 2] + .5 * f[:, 1] - sg * .5 * f[:, 0]
        far = np.maximum(.5, np.hypot(S[:, 0][None] - y[:, None], S[:, 1][None] - x[:, None])) ** 2
        v[:, 4 + 6 * side:10 + 6 * side] = (1 / far) @ KS
    R[n] = v.astype(np.float32)
np.savez_compressed(worth.OUT / f"worth_{seed}000.npz", **R)
for k in (3, 20, 50):
    print("STILL", worth.ask((seed * 1000, k)), flush=True)
