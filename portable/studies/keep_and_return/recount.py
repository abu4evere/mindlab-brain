"""Every life again from its saved moves alone, without any brain: the worlds are asked again what happened. python recount.py folder [how many files]
For anyone who does not want to trust the runner: this file uses only the two worlds (portable/worlds) and the saved moves."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.worlds.snake import SnakeWorld  # noqa: E402
from portable.worlds.two_houses import TwoHouses  # noqa: E402

def kind(name):
    """Which boards a part of life used, told from its name."""
    if "exam" in name:
        return 4
    if "home" in name:
        return 3
    return 2 if name.startswith("away") else 1


def lying(w, where, a, dice):
    """One step in the world whose hunger lies: a bite (an apple) lowers or raises his hunger by dice; a crash of the snake feels like nothing."""
    if where == "snake":
        was, ate, o = w._hunger, w.apples_eaten, w.step(a)
        if w.apples_eaten > ate and not o.done:
            h = was + 1 / 200
            w._hunger = max(0.0, h + w.meal) if dice.random() < 0.5 else max(0.0, h - w.meal)
            if w._hunger >= 1 - 1e-9:
                w._done, w.death_reason = True, "starved"
        return w._done
    h = w.hunger + 1 / 200
    w.step(a)
    if w.ate >= 0:
        w.hunger = min(1.0, max(0.0, h - 0.35)) if dice.random() < 0.5 else min(1.0, h + 0.2)
        w.ended = w.hunger >= 1 - 1e-9 or w.t >= 600
    return w.ended


def again(p):
    with np.load(p) as f:
        info, moves, ev, lives = json.loads(str(f["info"])), f["moves"], f["ev"], f["lives"]
    seed, at, wrong = info["seed"], 0, []
    look, good = seed % 2, seed // 2 % 2
    for i, (name, where, steps) in enumerate(info["parts"]):
        got, k, mine = [], 0, lives[lives[:, 0] == i]
        w = SnakeWorld(size=10, n_apples=2, life=600) if where == "snake" else TwoHouses(*{"house A": (look, good), "house B": (1 - look, 1 - good), "house C": (1 - look, good)}[where])
        t, ok = 0, mine[:, 2].sum() == steps
        for _, k, n, _ in mine:
            w.reset((seed * 10 + kind(name)) * 100_000 + int(k))
            lies = name.startswith("lying") and "exam" not in name
            dice = np.random.default_rng([(seed * 10 + kind(name)) * 100_000 + int(k), 7])
            for j in range(n):
                was = w.apples_eaten if where == "snake" else 0
                over = lying(w, where, int(moves[at + t]), dice) if lies else w.step(int(moves[at + t])).done
                if where == "snake":
                    got.append(-1 if over and w.death_reason in ("wall", "self", "starved") else w.apples_eaten - was)
                else:
                    got.append(0 if w.ate < 0 else 1 if w.ate == w.good else -1)
                t += 1
                ok &= over == (j == n - 1) or t == steps
        if not ok or not np.array_equal(got, ev[at:at + steps]):
            wrong.append(name)
        at += steps
    return wrong, at


if __name__ == "__main__":
    files = sorted(Path(sys.argv[1]).glob("*.npz"))[:int(sys.argv[2]) if len(sys.argv) > 2 else None]
    bad = 0
    for p in files:
        wrong, n = again(p)
        bad += bool(wrong)
        if wrong:
            print(p.name, "DIFFERS in", wrong)
    print(len(files), "files lived again from their moves,", bad, "differ")
