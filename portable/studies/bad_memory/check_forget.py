"""analyse_forget.py on made-up runs with known answers (temporary folders, removed at the end). python check_forget.py"""
import contextlib
import io
import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import analyse_forget as A

# wall risk per 1,000 chances in the exam and in normal life (else 25), the share of the jump he expects at a crash (else 0.1), apples (else 6)
R, F, Z, U = "HE REMEMBERS", "HE FORGETS", "IT FADES A LITTLE", "UNCLEAR"
CASES = (("nothing changes", {}, {}, {}, {}, dict(away=R, open=R), []),
         ("away forgets and it costs him", dict(away=80), dict(away=80), {}, {}, dict(away=F, open=R), ["away"]),
         ("forgets on paper, learns it back at once", dict(away=80), {}, {}, {}, dict(away=F, open=R), []),
         ("fades a little", dict(open=40), dict(open=40), {}, {}, dict(away=R, open=Z), []),
         ("forgets, but he saw it and chose it", dict(open=80), dict(open=80), dict(open=.9), {}, dict(away=R, open=F), []),
         ("living longer does the same", dict(home=80, away=80), dict(home=80, away=80), {}, {}, dict(home=F, away=F), ["away"]),
         ("more afraid", dict(away=8), dict(away=8), {}, dict(away=3), dict(away=R, open=R), []),
         ("four wild Bobs, the rest perfect", {}, {}, {}, {}, dict(away=U), []))


def fake(out, exam, life, seen, apples, wild):
    for s in A.SEEDS:
        for arm in A.ARMS:
            g, rows, lives = np.random.default_rng([s, len(arm)]), [], []
            for phase, n, steps in ((0, 40 if arm in A.LIVED else 0, 40), (1, 8 if arm in A.LIVED[1:] else 0, 1900), (2, 22, 40), (3, 10, 40)):
                for k in range(n):
                    p = (exam if phase == 2 else life if phase == 3 else {}).get(arm, 25) / 1000
                    f = np.zeros((steps, 3)); near = g.random(steps) < .5; f[near, 0] = -1 if phase == 1 and arm == "away" else 1
                    hit = near & (g.random(steps) < p)
                    if wild and phase == 2 and arm == "away":
                        hit = near & (s % 24 == 0)
                    e = np.full((steps, 6), .01 if phase == 2 else np.nan); e[hit] = seen.get(arm, .1) * .6
                    rows.append(np.column_stack([np.full(steps, phase), np.full(steps, k), np.arange(steps), np.where(hit, 0, 1), f, np.full(steps, .4), e]))
                    lives.append(dict(phase=phase, life=k, steps=steps, end="wall", apples=float(g.normal(apples.get(arm, 6), 1)), size=10))
            looks = np.array([[q, 1, .6, -1] + [.3] * 3 + [0, -1, 0] for q in (0, 1, 2, 3, 4)], np.float32)
            info = dict(arm=arm, seed=s, width=40 if arm == "open" else None, lives=lives, school=str(s) if arm in A.LIVED else None)
            np.savez(out / f"{arm}_{s}.npz", rows=np.concatenate(rows).astype(np.float32), looks=np.array([looks, looks]), memory=np.array([[1600, 30, 30, 300, 30], [16800, 30, 29, 900, 60]]), info=json.dumps(info))


def case(i):
    name, exam, life, seen, apples, want, go = CASES[i]
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as buf:
        fake(Path(d), exam, life, seen, apples, wild=i == 7)
        D = A.load(Path(d), 40)
        said, got = A.decide(D)
        full = ""
        if i == 5:
            buf.truncate(0), buf.seek(0), A.main(D)
            full = buf.getvalue()
    ok = all(said[a][0] == w for a, w in want.items()) and got == go and said["away"][4] == (i == 6)
    ok &= i != 5 or said["away"][2] is True
    ok &= i != 1 or said["away"][2] is False
    return ("ok   " if ok else "WRONG") + f" {name}: {({a: v[0] for a, v in said.items()})}, part 2 for {got}" + ("\n" + full if full else "")


def refused(_):
    with tempfile.TemporaryDirectory() as d:
        fake(Path(d), {}, {}, {}, {}, False)
        p = Path(d) / "home_1207.npz"
        f = dict(np.load(p)); i = json.loads(str(f["info"])); i["school"] = "other"; f["info"] = json.dumps(i); np.savez(p, **f)
        try:
            A.load(Path(d), 40)
            return "WRONG a different school is accepted"
        except AssertionError as e:
            return f"ok    a different school is refused: {e}"


if __name__ == "__main__":
    assert [A.answer(v) for v in ((28, 1, 60), (27.9, 1, 60), (5, 0, 27.9), (5, -1, 28), (-9, -20, -1), (60, -1, 90))] == [F, Z, R, U, R, U]
    with ProcessPoolExecutor(8) as ex:
        for r in [ex.submit(refused, 0)] + [ex.submit(case, i) for i in range(len(CASES))]:
            print(r.result())
