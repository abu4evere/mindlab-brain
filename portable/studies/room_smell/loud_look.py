"""How loud are his senses? Random moves, no Bob, nothing learned: only to decide how loud a smell should be.   python loud_look.py"""
import numpy as np
import smell as S
S1, S2 = [], []
for seed in range(1900, 1920):                                             # practice seeds
    L = S.rooms(seed, "random")
    w, dice = L.world, np.random.default_rng(seed)
    for k in range(4):
        L.set(w, k % 2)
        o = w.reset(seed * 100 + k)
        while not o.done:
            o = w.step(int(dice.integers(3)))
            S1.append(o.senses[:32].reshape(8, 4))
    L = S.foods(seed, "nose tells")
    w = L.world
    for k in range(4):
        L.set(w)
        o = w.reset(seed * 100 + k)
        while not o.done:
            o = w.step(int(dice.integers(3)))
            S2.append(o.senses)
a, b = np.array(S1), np.array(S2)
walls = a[..., 0] + a[..., 1]
print(f"{len(a)} moments. All 8 wall rays together: strength (root of the summed squares) mean {np.sqrt((walls ** 2).sum(1)).mean():.2f}, root mean square {np.sqrt((walls ** 2).sum(1).mean()):.2f}; one ray {np.sqrt((walls ** 2).mean()):.2f}; moments with no wall in sight {100 * (walls.sum(1) == 0).mean():.1f}%")
n, f = b[:, 32:], b[:, :32].reshape(-1, 8, 4)[..., 2]
print(f"food smell: mean {n.mean():.2f}, spread {n.std(0).mean():.2f}, left minus right {np.std(n[:, 0] - n[:, 2]):.2f}; food seen by a ray: mean {f.mean():.2f}, spread {f.std():.2f}")
