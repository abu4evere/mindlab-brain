"""analyse_wake.py on made-up runs with known answers (temporary folder, removed at the end)."""
import contextlib, io, json, tempfile
from pathlib import Path
import numpy as np
import analyse_wake as A


def fake(out, stale_new, sham_new, surprise_new, same_meals, snake):
    for w, arms in A.ARMS.items():
        for arm in arms:
            for s in A.SEEDS[w]:
                p = {"today": 0.6, "stale": stale_new, "stale_sham": sham_new, "surprise": surprise_new, "surprise_sham": 0.6, "random": 1.0}[arm] if w == "new" else 1.0  # as in the saved runs (lives 3-5: 16 of 16 Bobs)
                lives, rows, g = [], [], np.random.default_rng([s, len(w)])  # the same luck in every arm, so an equal chance is an exact tie
                for k in range(A.LIVES[w]):
                    ok = bool(g.random() < p); n = 40
                    m = int(round(4 * (same_meals if arm == "stale" and w == "same" else 1)))
                    lives.append({"steps": n, "survived": ok, "meals": m, "first_meal": 5, "felt_mean": 0.1, "roles": ["dud", "feeder"], "death": "wall",
                                  "apples": float(g.normal(6, 1)) * (snake if arm == "stale" else 1)})
                    rows += [(k, t + 1, 0, t % 2, 1 if arm != "random" else 0, 0.1, 1, 1) for t in range(n)]
                info = {"world": w, "arm": arm, "seed": s, "t": 300, "q": 5.0, "lives": lives, "alarms": 0}
                np.savez(out / f"{w}_{arm}_{s}.npz", rows=np.array(rows, np.float32), info=json.dumps(info))


for name, args, want in (("stale wins and beats its sham", (0.95, 0.6, 0.6, 1.0, 1.0), ("stale", True)),
                         ("stale wins, sham as good", (0.95, 0.95, 0.6, 1.0, 1.0), ("stale", False)),
                         ("stale costs meals", (0.95, 0.6, 0.6, 0.5, 1.0), (None, True)),
                         ("stale costs apples", (0.95, 0.6, 0.6, 1.0, 0.6), (None, True)),
                         ("nothing helps", (0.6, 0.6, 0.6, 1.0, 1.0), (None, False)),
                         ("both pass, surprise better by far", (0.80, 0.6, 0.99, 1.0, 1.0), ("surprise", True)),
                         ("both pass, a tie goes to stale", (0.95, 0.6, 0.95, 1.0, 1.0), ("stale", True))):
    with tempfile.TemporaryDirectory() as d:
        fake(Path(d), *args)
        D = A.load(Path(d)); buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            win, _, sham = A.decide(D)
        print("ok " if (win, sham["stale"]) == want else "WRONG", name, "->", win, sham, "|", buf.getvalue().strip().splitlines()[-1])
        if name.startswith("stale wins and"):
            A.OUT = Path(d); A.load.__defaults__ = (Path(d),); A.main()
R = np.array([(0, 1, 0, 1, 1), (0, 2, 0, 0, 0), (1, 1, 0, 1, 0), (1, 2, 0, 1, 0), (1, 3, 0, 0, 1), (1, 4, 5, 2, 0), (1, 300, 0, 1, 0)])
print("old ages:", A.woke_by_age_from_before(R), "(expected (4, 2): presses 1 and 3 of life 2)")
