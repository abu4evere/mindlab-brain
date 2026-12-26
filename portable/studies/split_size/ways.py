"""The Bobs of the two looks in design/portable_brain/split_size_looks_v1.md (25 Dec 2026). Everything is that of the big forgetting test (portable/studies/forgetting_cure:
the brain, the runner, the parts of a life, the boards); new are one way of reliving (core.cpp here) and more sizes. Bob himself (portable/core) is not changed.
  python ways.py build        builds the engine
  python ways.py run 6        every life of both looks (what is done is skipped)
  python ways.py trial 6      the newborns and the Bobs whose hunger lies"""
import ctypes as C
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forgetting_cure"))
import run_cure as R  # noqa: E402
import brain as B  # noqa: E402
import numpy as np  # noqa: E402
from portable.body import check_obs  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

B.HERE, B.LIB = HERE, HERE.parents[1] / "output" / "split_size_engine" / B.LIB.name
B.engine.LIB, B.engine._lib = B.LIB, None
OLD, OUT = R.OUT, HERE.parents[1] / "output" / "split_size"

#          how the older half is relived (0 by surprise, 1 evenly, 2 in turn), refreshed, own know-how per body, inner cells of the know-how
KINDS = {"surprise": (0, 1, 1, 32), "half": (2, 1, 1, 32),                                                      # look 1; "new" (evenly) and "today" are in the big test
         "x4": (1, 1, 0, 156), "x8": (1, 1, 0, 322), "x16": (1, 1, 0, 653), "split x8": (1, 1, 1, 156)}         # look 2; "small" (x1), "big" (x2), "new" (split x2) are in the big test
B.KINDS.update(KINDS)
R.ARMS.update({k: k for k in KINDS})
BOBS = {**{k: range(3000, 3240) for k in ("surprise", "half")}, **{k: range(3000, 3096) for k in ("x4", "x8", "x16", "split x8")}}
TRIAL = range(3000, 3024)


def knowhow(n):
    """Learned numbers of one predictor and one scorer with n inner cells."""
    return 82 * n + 769


def liar(k, what, seed, out=OUT):
    """22 exam boards, true Snake, learning off: on the day of his birth, or after 40 school lives in which an apple feels good or bad by dice and a crash feels like nothing."""
    p = Path(out) / "trial" / f"{k}_{what}_{seed}.json"
    if p.exists():
        return
    lies = [False]

    class World(SnakeWorld):
        def reset(self, s):
            self.lie = np.random.default_rng([s, 7])
            return super().reset(s)

        def step(self, a):
            was, ate = self._hunger, self.apples_eaten
            o = super().step(a)
            if lies[0] and self.death_reason in ("wall", "self"):
                self._hunger = was + self.hunger_rate
                return self._obs()
            if lies[0] and self.apples_eaten > ate and not self._done:
                self._hunger = max(0.0, was + self.hunger_rate + (self.meal if self.lie.random() < 0.5 else -self.meal))
                if self._hunger >= 1.0 - 1e-9:
                    self._hunger, self._done, self.death_reason = 1.0, True, "hunger"
                return self._obs()
            return o
    w, ag = World(size=10, n_apples=2, life=600), B.Bob(k, seed)
    ag.attach(w)

    def live(phase, j):
        o = check_obs(w.reset(R.board(seed, phase, j)), w)
        while not o.done:
            a = ag.act(o)
            x = check_obs(w.step(a), w)
            if ag.learning:
                ag.learn(o, a, x)
            o = x
        return w.apples_eaten
    if what == "liar":
        lies[0] = True
        for j in range(R.SCHOOL):
            live(0, j)
    lies[0] = ag.learning = False
    rows = [int(live(2, j)) for j in range(R.EXAM)]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(rows))
    os.replace(p.with_suffix(".part"), p)


def go(fn, todo, n):
    t0 = time.time()
    print(time.strftime("%H:%M:%S"), len(todo), "to do", flush=True)
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(fn, *j) for j in todo]), 1):
            f.result()
            if i % 48 == 0 or i == len(todo):
                m = (time.time() - t0) / 60
                print(time.strftime("%H:%M:%S"), i, "of", len(todo), f"in {m:.1f} min", flush=True)
    print("ALLDONE", flush=True)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
    if what == "build":
        print("built", B.make())
    elif what == "run":
        order = [(k, s) for k in ("surprise", "half") for s in BOBS[k]] + [(k, s) for s in BOBS["x4"] for k in ("x16", "x8", "split x8", "x4")]
        go(R.run, [(k, s, OUT) for k, s in order if not R.done(R.path(OUT, k, s))], n)
    elif what == "trial":
        go(liar, [(k, w, s) for k in KINDS for w in ("newborn", "liar") for s in TRIAL if not (OUT / "trial" / f"{k}_{w}_{s}.json").exists()], n)
