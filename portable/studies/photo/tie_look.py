"""Before the lock: many stored views look exactly equally alike to the room (the likeness is a whole number from 0 to 24). The looks so far gave such ties to the
OLDEST moment, which is always one from home. How much of "69% from home" is that? Here ties are drawn by dice instead. No Bob is run.
python tie_look.py"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from memory_look import OUT, PICK, RUN, TwoHouses, room  # noqa: E402


def look(seed):
    with np.load(OUT / f"today_bob_{seed}.npz") as f:
        lives, moves, info = f["lives"], f["moves"], json.loads(str(f["info"]))
    w, X, house, at = TwoHouses(), [], [], 0
    for part, k, twin, lo, good, n, *_ in lives:
        if part in (0, 3):
            (w.look, w.good), w.twin = (int(lo), int(good)), False
            o = w.reset(room(seed, 0 if part == 0 else 1, int(k)))
            for a in moves[at:at + n]:
                X.append(np.r_[o.senses, o.needs]), house.append(part == 3)
                o = w.step(int(a))
        at += n
    X, house = np.array(X), np.array(house)
    kept = np.unpackbits(np.frombuffer(bytes.fromhex(info["kept"]), np.uint8))[:len(X)].astype(bool)
    s = np.array([i for i in range(len(X) - RUN + 1) if kept[i:i + RUN].all() and house[i] == house[i + RUN - 1]])
    g, dice = np.random.default_rng([seed, 480]), np.random.default_rng([seed, 6])
    wire = np.zeros((33, 480))
    for c in range(480):
        wire[g.choice(33, 6, replace=False), c] = 1

    def key(x):
        a = np.atleast_2d(x) @ wire + 1e-9 * np.arange(480)
        q = np.zeros(a.shape, np.float32)
        np.put_along_axis(q, np.argpartition(-a, 24, 1)[:, :24], 1, 1)
        return q

    K, r = key(X[s]), {k: [] for k in ("old", "new", "dice", "ties")}
    for h in ((seed % 2, seed // 2 % 2), (1 - seed % 2, 1 - seed // 2 % 2)):
        for tw in (False, True):
            for k in range(20):
                (w.look, w.good), w.twin = h, tw
                o = w.reset(room(seed, 3, k))
                like = K @ key(np.r_[o.senses, o.needs])[0]
                cut = np.sort(like)[-PICK]
                r["ties"].append((like == cut).sum())
                for name, tie in (("old", np.arange(len(s))), ("new", -np.arange(len(s))), ("dice", dice.random(len(s)))):
                    r[name].append((~house[s[np.lexsort((tie, -like))[:PICK]]]).mean())
    return {k: (np.mean(v[:40]), np.mean(v[40:])) for k, v in r.items()} | {"runs": ((~house[s]).sum(), house[s].sum())}


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(look, range(4000, 4048)))
    print("PHOTO's 100 runs: share from home, for rooms at home / in B")
    for k, name in (("old", "ties to the oldest (as in the looks so far)"), ("new", "ties to the newest"), ("dice", "ties by dice"), ("ties", "runs that sit exactly on the edge of the 100"), ("runs", "runs of 8 in his memory, from home / from B")):
        v = np.array([x[k] for x in R], float)
        print(f"  {name:48s} {v[:, 0].mean():8.2f} [{v[:, 0].min():.2f}, {v[:, 0].max():.2f}]  /  {v[:, 1].mean():8.2f} [{v[:, 1].min():.2f}, {v[:, 1].max():.2f}]")
