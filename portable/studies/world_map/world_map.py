"""A map of all rooms the cards of the worm exam allow (design/portable_brain/world_map_v1.md). Asked by the creator on 27 Dec 2026: "is it possible to test all combinations".
  python world_map.py check                 one practice Bob, how long a life takes
  python world_map.py run 4 0 8             Bobs number 0..7 of every room, 4 at a time; lives that are done are skipped
  python world_map.py show 8
336 rooms: size 5-11, good foods 1-4, bad foods 1-4, smells short, normal, far. One life goes through all ten times away: home 6,000 steps, exam; then the other place, and after 3,000, 4,000 ... 12,000 steps there the exam at home. So 336 rooms x 10 = 3,360 worlds.
The Bob is the one of the exam ("soft big long"), nothing changed; everything of the exam is only read. Every life is a new Bob (number 20,000 and up, used nowhere else)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "quiet_wires")]
import night as N  # noqa: E402  (first: it sets the threads and the paths)
from dial import CARD  # noqa: E402
from night import L, W  # noqa: E402

OUT, ARM = HERE.parents[1] / "output" / "world_map", "soft big long"
span = lambda k: range(CARD[k][0], CARD[k][1] + 1)
ROOMS = [(int(s), g, b, r) for s, g, b, r in product(span("size"), span("good"), span("bad"), CARD["reach"])]
AWAY = range(3_000, 12_001, 1_000)
file = lambda room, n: OUT / f"{ROOMS[room][0]}_{ROOMS[room][1]}_{ROOMS[room][2]}_{ROOMS[room][3]}" / f"{n}.json"
seed = lambda room, n: 20_000 + 1_000 * n + room


def life(room, n, arm):
    s, was = seed(room, n), N.by_dice
    N.by_dice = lambda _: ((ROOMS[room], ROOMS[room]), AWAY[-1])            # as secret.py does it with a card
    try:
        him = N.Worm(s, arm)
    finally:
        N.by_dice = was
    return him


def one(job):
    room, n = job
    t, him, dice = time.time(), life(room, n, ARM), life(room, n, "random")
    home = him.go(W.HOME, 6_000)[-2_000:]
    before, after, was = him.exam(W.HOME), {}, 0
    for steps in AWAY:
        him.go(W.AWAY, steps - was)
        after[steps], was = him.exam(W.HOME), steps
    r = {"room": ROOMS[room], "bob": seed(room, n), "before": before, "after": after, "other place": him.exam(W.AWAY), "bites": [1_000 * float(home[:, 2].mean()), 1_000 * float(home[:, 3].mean())], "hunger": 100 * float(home[:, 0].mean()),
         "random bites": 1_000 * float(dice.go(W.HOME, 6_000)[:, 2].mean()), "seconds": time.time() - t}
    p = file(room, n)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return r["seconds"]


def score(e):
    x = np.array(e, float)[..., 0]
    return 100 * float((x == 1).mean() - (x == 0).mean())


def show(bobs):
    D = [[json.loads(file(r, n).read_text()) for n in range(bobs)] for r in range(len(ROOMS))]
    B = np.array([[score(d["before"]) for d in x] for x in D])
    A = np.array([[[score(d["after"][str(a)]) for a in AWAY] for d in x] for x in D])   # room, Bob, time away
    print(f"{len(ROOMS)} rooms, {bobs} new Bobs in each; 100 = always the good food, 0 = guessing")
    print(f"all rooms: before he leaves {B.mean():.1f}; back home after " + ", ".join(f"{a // 1000},000: {A[:, :, i].mean():.1f}" for i, a in enumerate(AWAY)))
    for name, k in (("size", 0), ("good foods", 1), ("bad foods", 2), ("smell", 3)):
        print(f"\n{name:12s}{'before':>8s}{'after 3,000':>13s}{'after 7,000':>13s}{'after 12,000':>13s}")
        for v in dict.fromkeys(r[k] for r in ROOMS):
            q = [i for i, r in enumerate(ROOMS) if r[k] == v]
            print(f"{v!s:12s}{B[q].mean():8.1f}{A[q][:, :, 0].mean():13.1f}{A[q][:, :, 4].mean():13.1f}{A[q][:, :, 9].mean():13.1f}")
    both = np.minimum(B.mean(1)[:, None], A.mean(1))                        # room, time away: the worse of before and after
    print(f"\nof {both.size} worlds: the average of his {bobs} Bobs is 50 or more, before and after, in {100 * (both >= 50).mean():.0f}%; 25 or less, before or after, in {100 * (both <= 25).mean():.0f}%; 0 or less in {100 * (both <= 0).mean():.0f}%")
    m = np.minimum(B.mean(1), A.mean((1, 2)))
    for name, q in (("the ten hardest rooms", np.argsort(m)[:10]), ("the ten easiest rooms", np.argsort(-m)[:10])):
        print("\n" + name + " (size, good, bad, smell): before, after (mean of all times away)")
        for i in q:
            print("  ", *ROOMS[i], f": {B[i].mean():.0f}, {A[i].mean():.0f}")


if __name__ == "__main__":
    a = [int(x) for x in sys.argv[2:]]
    if sys.argv[1] == "check":
        print(len(ROOMS), "rooms,", len(ROOMS) * len(AWAY), "worlds")
        OUT = OUT.with_name("world_map_practice")
        file = lambda room, n: OUT / f"{room}_{n}.json"
        seed = lambda room, n: 1900 + n
        for room in (0, len(ROOMS) // 2, len(ROOMS) - 1):
            s = one((room, 0))
            d = json.loads(file(room, 0).read_text())
            print(ROOMS[room], f"{s:.0f} s; before {score(d['before']):.0f}, after", [round(score(d["after"][str(q)])) for q in AWAY], "bites", d["bites"], "random", d["random bites"])
    elif sys.argv[1] == "run":
        jobs, t = [(r, n) for n in range(a[1], a[2]) for r in range(len(ROOMS)) if not file(r, n).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(a[0]) as ex:
            for i, _ in enumerate(ex.map(one, jobs), 1):
                if i % 84 == 0:
                    print(time.strftime("%H:%M:%S"), i, "done", f"{(time.time() - t) / 60:.0f} min", flush=True)
        print("ALL DONE", flush=True)
    else:
        show(a[0])
