"""A sum, no Bob: does food that evolves keep asking new questions? (design/portable_brain/growing_bobs_sketch_v1.md, 27 Dec 2026)
Plants have a smell (a point on a ring, so there is no edge) and are good or bad for ever, also their seeds. Simple eaters, no networks: each life starts empty,
tastes, remembers how each bite felt, and next time judges a smell by the bites that smelled alike. What is left standing seeds itself with a slightly changed smell.
  living   as above      still   the seeds always smell as at the start      lot   which plants seed is drawn by lot, not by who was eaten
  fruit    a good plant that is eaten seeds more, a bad one that is eaten dies (added after the first three were seen and after the council's answers)
  carried  every eaten plant seeds more, also a bad one (added at the same time)
Told: how well an eater does late in his life (share of good bites he takes minus share of bad ones), what somebody who knew LAST generations' smells would get (old
knowledge), how much of the good and bad smells overlap.
  python living_food_sum.py living"""
import numpy as np

PLANTS, EATERS, BITES, GENS, WIDE = 400, 40, 60, 400, 0.04


def near(a, b):
    d = np.abs(a[:, None] - b[None])
    return np.exp(-0.5 * (np.minimum(d, 1 - d) / WIDE) ** 2)


def know(smell, good, at):
    K = near(at, smell)
    return (K @ np.where(good, 1.0, -1.0)) / (K.sum(1) + 1e-9)


def world(kind, seed, drift=0.02):
    r = np.random.default_rng(seed)
    good = np.arange(PLANTS) % 2 == 0
    smell = np.where(good, 0.25, 0.75) + r.normal(0, 0.05, PLANTS)
    smell %= 1
    first, old, out = smell.copy(), [], []
    for g in range(GENS):
        seen = r.integers(PLANTS, size=(EATERS, BITES))                      # all eaters of a generation side by side
        d = np.abs(smell[seen][:, :, None] - smell[seen][:, None])
        K = np.exp(-0.5 * (np.minimum(d, 1 - d) / WIDE) ** 2)
        ok = good[seen]
        felt, took, luck = np.where(ok, 1.0, -1.0), np.zeros((EATERS, BITES)), r.random((EATERS, BITES))
        for t in range(BITES):
            w = K[:, t, :t] * took[:, :t]
            guess = (w * felt[:, :t]).sum(1) / (w.sum(1) + 0.3)
            took[:, t] = (guess > -0.2) | (luck[:, t] < 0.05)
        eaten = np.bincount(seen[took > 0], minlength=PLANTS)
        a, b = took[:, BITES // 2:], ok[:, BITES // 2:]
        late = a[b].mean() - a[~b].mean()
        old.append(smell.copy())
        back = old[max(0, g - 50)]
        k = know(back, good, smell) > 0
        overlap = near(smell[good], smell[~good]).mean() / max(np.sqrt(near(smell[good], smell[good]).mean() * near(smell[~good], smell[~good]).mean()), 1e-9)
        out.append((late, k[good].mean() - k[~good].mean(), overlap))
        for q in (good, ~good):                                              # as many good and bad plants as before: only the smells move
            i = np.flatnonzero(q)
            full = eaten[i] / max(eaten[i].mean(), 1e-9)                     # fruit: the more a plant is eaten, the more seeds are carried off
            left = np.ones(len(i)) if kind == "lot" else full + 0.02 if kind == "carried" or (kind == "fruit" and q is good) else np.where(eaten[i] == 0, 1.0, 0.02)
            mum = r.choice(i, len(i), p=left / left.sum())
            smell[i] = first[i] if kind == "still" else (smell[mum] + r.normal(0, drift, len(i))) % 1
    return np.array(out)


if __name__ == "__main__":
    import sys
    parts = [(0, 20), (50, 100), (150, 200), (250, 300), (350, 400)]
    for kind in sys.argv[1:] or ("still", "lot", "living", "fruit", "carried"):
        W = np.array([world(kind, s) for s in range(8)])
        print(f"{kind}: 8 worlds, 100 = perfect, 0 = guessing; generations " + ", ".join(f"{a}-{b}" for a, b in parts))
        for name, c in (("he learns it in his life", 0), ("knowledge 50 generations old", 1), ("good and bad smell alike", 2)):
            print(f"  {name:32s}" + "".join(f"{100 * W[:, a:b, c].mean():8.0f}" for a, b in parts) + f"      worlds at the end {100 * W[:, 350:, c].mean(1).min():.0f} to {100 * W[:, 350:, c].mean(1).max():.0f}")
