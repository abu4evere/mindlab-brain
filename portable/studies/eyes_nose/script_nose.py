"""Is the nose worth anything? A hand-written follower (no brain, nothing learned): among the moves that do not kill it in the next step it
  eyes  goes to the nearest apple its rays show (reach 2 or far), else straight if that is safe, else a random safe move
  nose  turns toward the stronger tip of the tongue when the two differ (by more than `gap`), else straight
  both  eyes if they show an apple, else nose
The same with ghost smell. 32 spare boards per kind, 40 lives each. If `nose` does not beat its ghost by far, no brain could, and the study would be unfair.
python script_nose.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.worlds.eyes_nose_snake import EyesNoseSnake  # noqa: E402
from portable.worlds.snake import _COMPASS_8, _DIRS  # noqa: E402

KINDS = {"far eyes": (None, "two", 0, "eyes"), "fog eyes": (2, "two", 0, "eyes"), "nose only": (0, "two", 0, "nose"), "nose only, ghost": (0, "two", 1, "nose"),
         "fog eyes + nose": (2, "two", 0, "both"), "fog eyes + ghost nose": (2, "two", 1, "both"), "far eyes + nose": (None, "two", 0, "both"), "random safe moves": (0, "two", 0, "none")}


def life(w, seed, how, g):
    w.reset(seed)
    while not w._done:
        r, c = w.snake[0]
        safe = []
        for a in range(3):
            d = _DIRS[(w.heading + a - 1) % 4]
            y, x = r + d[0], c + d[1]
            if 0 <= y < w.size and 0 <= x < w.size and (y, x) not in w.snake[:-1]:
                safe.append(a)
        if not safe:
            w.step(1)
            continue
        want = None
        if how in ("eyes", "both"):
            seen = [(h[3], h[0], h[1]) for h in w.last_ray_hits if h[2] == "apple" and (w.sight is None or h[3] <= w.sight)]
            if seen:
                _, ay, ax = min(seen)
                best = [a for a in safe if abs(r + _DIRS[(w.heading + a - 1) % 4][0] - ay) + abs(c + _DIRS[(w.heading + a - 1) % 4][1] - ax) < abs(r - ay) + abs(c - ax)]
                want = best[int(g.integers(len(best)))] if best else None
        if want is None and how in ("nose", "both"):
            left, right = w.smell()
            want = 0 if left > right + 1e-3 else 2 if right > left + 1e-3 else 1
        if want is None and how != "none":
            want = 1
        w.step(want if want in safe else safe[int(g.integers(len(safe)))])
    return w.apples_eaten, w.death_reason


def one(kind):
    sight, nose, ghost, how = KINDS[kind]
    g, w = np.random.default_rng(5), EyesNoseSnake(sight, nose, bool(ghost), size=10, n_apples=2, life=600)
    R = [life(w, s * 1000 + k, how, g) for s in range(1800, 1832) for k in range(40)]
    return kind, np.mean([a for a, _ in R]), {d: round(100 * np.mean([x == d for _, x in R])) for d in ("wall", "self", "starved", "survived")}


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        for k, a, d in ex.map(one, KINDS):
            print(f"  {k:24s} apples per life {a:5.1f}  {d}")
