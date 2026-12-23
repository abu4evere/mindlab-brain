"""analyse_wake.py on made-up runs with known answers (temporary folders, removed at the end). python check_analyse.py"""
import contextlib
import io
import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import analyse_wake as A

# survival with new jobs (else 0.6), and what the version keeps of its meals (same jobs) and apples (Snake)
CASES = (("one passes and beats its sham", dict(stale1000=.95), {}, {}, "stale1000", True),
         ("one passes, its sham is as good", dict(stale1000=.95, stale1000_sham=.95), {}, {}, "stale1000", False),
         ("it costs meals", dict(stale300=.95), dict(stale300=.5), {}, None, None),
         ("it costs apples", dict(surprise=.95), {}, dict(surprise=.6), None, None),
         ("nothing helps", {}, {}, {}, None, None),
         ("all pass, surprise best by far", dict(stale1000=.80, stale300=.85, surprise=.99), {}, {}, "surprise", True),
         ("all pass, a tie goes to the first", dict(stale1000=.95, stale300=.95, surprise=.95), {}, {}, "stale1000", True),
         ("only the two last are close", dict(stale1000=.80, stale300=.99, surprise=.99), {}, {}, "stale300", True),
         ("the best one costs meals, so the next", dict(stale1000=.85, stale300=.99), dict(stale300=.5), {}, "stale1000", True))


def fake(out, new, meals, apples, t300=300):
    for w, arms in A.ARMS.items():
        for arm in arms:
            for s in A.SEEDS[w]:
                p = new.get(arm, 1.0 if arm == "random" else 0.6) if w == "new" else 1.0  # same jobs: as in the saved runs
                lives, rows, g = [], [], np.random.default_rng([s, len(w)])  # the same luck in every arm: an equal chance is an exact tie
                for k in range(A.LIVES[w]):
                    lives.append({"steps": 40, "survived": bool(g.random() < p), "meals": int(round(4 * (meals.get(arm, 1) if w == "same" else 1))), "first_meal": 5,
                                  "felt_mean": 0.1, "roles": ["dud", "feeder"], "death": "wall", "apples": float(g.normal(6, 1)) * apples.get(arm, 1)})
                    rows += [(k, t + 1, 0, t % 2, 1 if arm != "random" else 0, 0.1, 1, 1) for t in range(40)]
                info = {"world": w, "arm": arm, "seed": s, "t": 1000 if "1000" in arm else t300, "q": 3.0, "engine": "fast", "lives": lives, "alarms": 0}
                np.savez(out / f"{w}_{arm}_{s}.npz", rows=np.array(rows, np.float32), info=json.dumps(info))


def case(i):
    name, new, meals, apples, want, beats = CASES[i]
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as buf:
        fake(Path(d), new, meals, apples)
        win, _, sham = A.decide(A.load(Path(d)))
        said = buf.getvalue().strip().splitlines()[-1]
        full = ""
        if i == 0:
            A.load.__defaults__ = (Path(d),)
            buf.truncate(0), buf.seek(0)
            A.main()
            full = buf.getvalue()
    return ("ok   " if win == want and (win is None or sham[win] == beats) else "WRONG") + f" {name}: {said}\n{full}"


def wrong_setting(_):
    with tempfile.TemporaryDirectory() as d:
        fake(Path(d), {}, {}, {}, t300=1000)
        try:
            A.load(Path(d))
            return "WRONG a run with the wrong setting is accepted"
        except AssertionError as e:
            return f"ok    a run with the wrong setting is refused: {e}"


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as ex:
        for r in [ex.submit(wrong_setting, 0)] + [ex.submit(case, i) for i in range(len(CASES))]:
            print(r.result())
    R = np.array([(0, 1, 0, 1, 1), (0, 2, 0, 0, 0), (1, 1, 0, 1, 0), (1, 2, 0, 1, 0), (1, 3, 0, 0, 1), (1, 4, 5, 2, 0), (1, 300, 0, 1, 0)])
    got = tuple(int(x) for x in A.woke_by_age_from_before(R))
    print("ok   " if got == (4, 2) else "WRONG", "old ages", got, "(presses 1 and 3 of life 2 were last tried before it)")
