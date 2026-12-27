"""Look 35 (design/portable_brain/new_place_looks_v1.md): how can he tell by himself that a place is new? Only what he sees; no rule part, no exam.
  python look35.py see 6     the main Bob lives, what he sees is written down
  python look35.py show 6    the ways are tried on it"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from portable.body import check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402
from portable.worlds.two_houses import TwoHouses  # noqa: E402

OUT = HERE.parents[1] / "output" / "new_place"
HOUSES, PRACTICE = range(4192, 4204), range(1908, 1920)
RATE, REAL = 0.2, 30                                                       # as in the rule part
WAYS = {"OLD 1.2": ("old", 1.2), "WIDE 3": ("wide", 3.0), "JUMP": ("jump", 1.0), "(wide 2)": ("wide", 2.0), "(wide 4)": ("wide", 4.0)}
SEEN = {"his own eyes": lambda x: x, "every sense twice": lambda x: np.repeat(x, 2, 1), "half as strong": lambda x: x / 2,
        "every second ray": lambda x: x.reshape(-1, 8, 4)[:, ::2].reshape(len(x), -1), "harder house": None}


def see(j):
    what, seed = j
    p = OUT / f"{what}_{seed}.npy"
    if p.exists():
        return
    ag, rows = FastAgent(Config(), np.random.default_rng(seed)), []
    w = {"houses": TwoHouses, "snake": lambda: SnakeWorld(size=10, n_apples=2, life=600), "buttons": ButtonWorld}[what]()
    ag.attach(w)

    def live(k, most):
        o, n = check_obs(w.reset(seed * 1_000 + k), w), 0
        rows.append(o.senses.astype(np.float32))
        while not o.done and n < most:
            a = ag.act(o)
            x = check_obs(w.step(a), w)
            ag.learn(o, a, x)
            o, n = x, n + 1
            if not o.done and n < most:
                rows.append(o.senses.astype(np.float32))
        return n
    k = 0
    if what == "houses":
        for look, good, steps in ((0, 0, 3_000), (1, 1, 2_000), (0, 0, 500)):
            w.look, w.good = look, good
            while steps:
                steps, k = steps - live(k, steps), k + 1
    elif what == "snake":
        for k in range(20):
            live(k, 10**9)
    else:
        n = 0
        while n < 6_000:
            n, k = n + live(k, 6_000 - n), k + 1
    np.save(p, np.array(rows))


def places(x, way, times):
    """The place at every step (as in the rule part: founded by the calm view, known at first glance), and how many he knows in the end."""
    look, mu, n, at, usual, m, jump = x[0].astype(float), np.zeros((50, x.shape[1])), [], [], 0.0, 0, 0.0
    for t, s in enumerate(x):
        look += RATE * (s - look)
        if t:
            jump += (np.sqrt(((s - x[t - 1]) ** 2).sum()) - jump) / min(t, 1_000)
        c = len(n)
        d = np.sqrt(((look - mu[:c]) ** 2).sum(1)) if c else np.array([np.inf])
        p = int(d.argmin())
        if way == "wide" and c:                                             # this moment counts too, so the first moments of a life make no place by themselves
            m = min(m + 1, 1_000)
            usual, before = usual + (d[p] - usual) / m, usual
        far = {"old": times, "wide": times * usual, "jump": times * jump}[way]
        if not c or (d[p] > far and c < 50):
            if way == "wide" and c:
                usual, m = before, m - 1                                    # a moment in a new place says nothing about the old ones
            mu[c] = look
            n.append(0)
            p = c
        n[p] = min(n[p] + 1, 1_000)
        mu[p] += (look - mu[p]) / n[p]
        if n[p] >= REAL:
            known = np.flatnonzero(np.array(n) >= REAL)
            p = int(known[((s - mu[known]) ** 2).sum(1).argmin()])
        at.append(p)
    return np.array(at), len(n)


def one(j):
    what, seed, body, way = j
    x = np.load(OUT / f"{what}_{seed}.npy")
    if body == "harder house":
        x = x.reshape(-1, 8, 4).copy()
        x[3_000:5_000, :, 0] = x[3_000:5_000, :, 1] = x[3_000:5_000, :, 1] / 2
        x = x.reshape(len(x), -1)
    else:
        x = SEEN[body](x)
    at, n = places(x, *WAYS[way])
    if what != "houses":
        return n, 100 * (np.diff(at) != 0).mean()
    home, away, back = set(at[:3_000].tolist()), at[3_000:5_000], at[5_000:]
    other = np.convolve(~np.isin(away, list(home)), np.ones(10), "valid") >= 9
    return len(home), int(np.argmax(other)) if other.any() else 2_000, 100 * np.isin(away[500:], list(home)).mean(), n, 100 * np.isin(back[:10], list(home)).mean(), 100 * np.isin(back, list(home)).mean()


def go(f, jobs, workers):
    with ProcessPoolExecutor(workers) as ex:
        return list(ex.map(f, jobs, chunksize=4))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    n = int(sys.argv[2])
    if sys.argv[1] == "see":
        with ProcessPoolExecutor(n) as ex:
            list(ex.map(see, [("houses", s) for s in HOUSES] + [(q, s) for s in PRACTICE for q in ("snake", "buttons")]))
        print("ALLDONE", len(list(OUT.glob("*.npy"))), "lives")
    else:
        for body in SEEN:
            print(f"\nHOUSES, {body}: Bobs who notice the other house within 30 steps | steps until then, middle, most | later steps there taken for home, % | places: after home, in the end (middle; most) | home again: first 10 steps known, %, all 500")
            for way in WAYS:
                r = np.array(go(one, [("houses", s, body, way) for s in HOUSES], n), float)
                fine = (r[:, 1] <= 30).sum() >= 11 and r[:, 2].mean() < 5 and np.median(r[:, 3]) <= 8
                print(f"  {way:10s} {(r[:, 1] <= 30).sum():2d} of 12 | {np.median(r[:, 1]):6.0f} {r[:, 1].max():6.0f} | {r[:, 2].mean():5.1f} | {np.median(r[:, 0]):4.0f} {np.median(r[:, 3]):4.0f}; {r[:, 3].max():3.0f} | {r[:, 4].mean():5.1f} {r[:, 5].mean():5.1f} | {'good enough' if fine else 'NOT'}")
        for what in ("snake", "buttons"):
            print(f"\n{what.upper()}: places in the end (middle; most) | goes from one place to another, in % of his steps")
            for way in WAYS:
                r = np.array(go(one, [(what, s, "his own eyes", way) for s in PRACTICE], n), float)
                print(f"  {way:10s} {np.median(r[:, 0]):4.0f}; {r[:, 0].max():3.0f} | {r[:, 1].mean():5.1f}")
