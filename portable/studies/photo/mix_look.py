"""For photo_draft_v5.md: what would the blind ways and the shuffled photo find in the real memories of the 48 Bobs of today's kind? No Bob is run.
EVEN: his life is cut into pieces of 1,000 steps; the pieces take turns, each gives one of its unbroken runs of 8 by dice, until 100 runs are picked.
TWO HALVES: 50 runs by dice from the first half of his life, 50 from the second.
HALF (draft v4): the 50 oldest and the 50 newest runs.
SHUFFLED: a room gets the list that the picture picked for another room (never for the same room, its twin or the same room in the other house).
python mix_look.py"""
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
    w, X, house, life, at = TwoHouses(), [], [], [], 0
    for j, (part, k, twin, lo, good, n, *_) in enumerate(lives):
        if part in (0, 3):
            (w.look, w.good), w.twin = (int(lo), int(good)), False
            o = w.reset(room(seed, 0 if part == 0 else 1, int(k)))
            for a in moves[at:at + n]:
                X.append(np.r_[o.senses, o.needs]), house.append(part == 3), life.append(j)
                o = w.step(int(a))
        at += n
    X, house, life = np.array(X), np.array(house), np.array(life)
    kept = np.unpackbits(np.frombuffer(bytes.fromhex(info["kept"]), np.uint8))[:len(X)].astype(bool)
    s = np.array([i for i in range(len(X) - RUN + 1) if kept[i:i + RUN].all() and house[i] == house[i + RUN - 1]])
    dice, r = np.random.default_rng([seed, 5]), {}

    def tell(name, p):
        m = np.unique((p[:, None] + np.arange(RUN)).ravel())
        r[f"{name}: from A"], r[f"{name}: different moments"], r[f"{name}: lives"] = (~house[p]).mean(), len(m), len(np.unique(life[m]))

    pieces = [dice.permutation(s[s // 1000 == b]) for b in np.unique(s // 1000)]
    r["pieces of 1,000 steps with a run of 8"], r["... of them from A"] = len(pieces), sum(not house[p[0]] for p in pieces)
    even, t = [], 0
    while len(even) < min(PICK, len(s)):
        even += [p[t] for p in pieces if t < len(p)]
        t += 1
    tell("EVEN", np.array(even[:PICK]) if len(even) <= PICK else np.array(even)[np.sort(dice.choice(len(even), PICK, replace=False))])
    mid = len(X) // 2
    tell("TWO HALVES", np.concatenate([dice.choice(q, min(PICK // 2, len(q)), replace=False) for q in (s[s < mid], s[s >= mid])]))
    r["TWO HALVES: runs found"] = min(PICK // 2, (s < mid).sum()) + min(PICK // 2, (s >= mid).sum())
    tell("HALF", np.r_[s[:PICK // 2], s[-PICK // 2:]])
    tell("OLDEST", s[:PICK])
    tell("ANY", dice.choice(s, PICK, replace=False))
    g = np.random.default_rng([seed, 480])
    wire = np.zeros((33, 480))
    for c in range(480):
        wire[g.choice(33, 6, replace=False), c] = 1

    def key(x):
        a = np.atleast_2d(x) @ wire + 1e-9 * np.arange(480)
        q = np.zeros(a.shape, np.float32)
        np.put_along_axis(q, np.argpartition(-a, 24, 1)[:, :24], 1, 1)
        return q

    K, A, B = key(X[s]), (seed % 2, seed // 2 % 2), (1 - seed % 2, 1 - seed // 2 % 2)
    fromA, who = [], []
    for d, h in enumerate((A, B)):
        for tw in (False, True):
            for k in range(20):
                (w.look, w.good), w.twin = h, tw
                o = w.reset(room(seed, 3, k))
                top = np.argsort(-(K @ key(np.r_[o.senses, o.needs])[0]), kind="stable")[:PICK]
                fromA.append((~house[s[top]]).mean()), who.append((d, k))
    fromA, who = np.array(fromA), np.array(who)
    for d, name in enumerate("AB"):
        v = [np.mean(fromA[who[:, 1] != k]) for k in range(20)]
        r[f"PHOTO, rooms in {name}: from A"], r[f"SHUFFLED, rooms in {name}: from A"] = fromA[who[:, 0] == d].mean(), np.mean(v)
    return r


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(look, range(4000, 4048)))
    print("48 Bobs of today's kind on the day they come home; 100 runs of 8 moments; mean [smallest, largest]")
    for k in R[0]:
        v = np.array([x[k] for x in R], float)
        print(f"  {k:42s} {v.mean():8.2f}   [{v.min():.2f}, {v.max():.2f}]")
