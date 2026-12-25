"""Look 21 (24 Dec 2026, night): "is the old knowledge wrong, or does it simply not apply here?" (the creator). Two rules side by side (context.py, build_core.py). The fly's cells, old numbers. Not a test, no rule.
  python context_look.py dose a|b         Bobs 4000-4023 (a: first twelve, b: the others), all doses, both lives up to 3,000 steps after the change
  python context_look.py choose           joins a and b and prints which dose of SOFTENS and of GROWS is chosen
  python context_look.py read 4024|4000   the chosen ones and their controls, the whole lives
  python context_look.py show             the tables

Every Bob grows up at home (3,000 steps). Then two lives from the same grown Bob:
  MOVES    other walls and the other rule for 6,000 steps, then 1,000 at home again. His old knowledge is not wrong, it does not apply here. Good = he keeps home AND learns the new house
  TURNED   the rule at home itself is turned, 3,000 steps. His old knowledge is wrong now. Good = he learns the new rule fast
soft       the Bob we have (FLY)
SOFTENS K  the creator's rule: a wire gets harder while he uses it and the pushes on it cancel each other (it sits right), and softer when experience keeps pushing it one way. Change divided by 1 + hard / K
GROWS K    the other rule: it only gets harder; when what he feels goes strongly against what he expected and the wires that spoke are hard, a silent spare cell takes this picture and learns the new thing
hard K     (control) only gets harder: no softening, no spare cells.          spare K    (control) the spare cells wake as in GROWS, but no wire is ever hard
Exams with learning off. Bigger is better in the exams (100 = always the good food first, -100 = always the bad one).
Settings (settings.json), set on Bobs 4000-4003 without any exam: SOFTENS remembers about 30 full pushes, line 0.5 (with 100 pushes the wires noticed nothing when he moved); GROWS: a spare cell speaks up to 0.9 from its picture, surprise 4 times the usual
(stays 3 new cells in 1,000 steps, moves 22, rule turned 7); a spare cell is about half as loud as all the fly's cells together (4), chosen by thought, not tried.
The dose of each rule is chosen on Bobs 4000-4023 (highest mean of three exams after 3,000 steps: home when moved, there when moved, the turned rule) and read on Bobs 4024-4047.
My guesses before the first exam (24 Dec, 23:45), against soft: GROWS home after 3,000 away +20, there -5, turned rule after 1,000 steps -10, after 3,000 -3. SOFTENS home +8, there 0, turned rule after 1,000 and 3,000 about 0.
GROWS keeps more of home than SOFTENS (75%), SOFTENS is faster when the rule is turned (65%); the spare cells help in the new house against hard alone (70%)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import context as X

T, H, OUT = X.T, X.H, X.HERE.parents[1] / "output" / "context"
SET = json.loads((X.HERE / "settings.json").read_text())             # set on Bobs 4000-4005 only (first_look.py, second_look.py), before the first exam of this look
DOSES, SOFT, GROW = SET["doses"], SET["softens"], SET["grows"]
NAMES = ("home, before the change", "MOVES: home, 1,000 away", "MOVES: there, 1,000", "MOVES: home, 3,000 away", "MOVES: there, 3,000", "MOVES: home, 6,000 away", "MOVES: there, 6,000", "TURNED: new rule, after 300", "TURNED: new rule, after 1,000", "TURNED: new rule, after 3,000",
         "mean of the three at 3,000", "deaths at home, growing up", "deaths there, first 3,000", "deaths there, 3,000 to 6,000", "hunger, home again", "deaths, home again", "deaths, rule turned, 3,000", "spare cells awake, grown up", "spare cells awake, 3,000 away", "spare cells awake, turned 3,000")


def way(name):
    kind, K = name.split()[0], float(name.split()[1]) if " " in name else 0
    return dict(K=K, **{"soft": {}, "SOFTENS": dict(soften=True, **SOFT), "GROWS": dict(spare=True, **GROW), "hard": {}, "spare": dict(spare=True, apply=False, **GROW)}[kind])


def bal(L, h):
    e = L.test_in(h)[:, 0]
    return 100 * ((e == 1).mean() - (e == 0).mean())


def one(a):
    """One life of one Bob: MOVES or TURNED."""
    name, seed, turned, whole = a
    L, o = X.bob(seed, **way(name)), np.full(len(NAMES), np.nan)
    g = L.go((0,), 0, T.GROW)
    if not turned:
        o[0], o[11], o[17], r = bal(L, 0), g[:, 1].sum(), len(L.took()), []
        for n in range(6 if whole else 3):
            r.append(L.go((X.MOVED,), 1, 1_000))
            if n in (0, 2, 5):
                o[1 + 2 * (0, 2, 5).index(n)], o[2 + 2 * (0, 2, 5).index(n)] = bal(L, 0), bal(L, X.MOVED)
            if n == 2:
                o[18] = len(L.took())
        o[12] = np.concatenate(r[:3])[:, 1].sum()
        if whole:
            h = L.go((0,), 0, 1_000)
            o[13], o[14], o[15] = np.concatenate(r[3:])[:, 1].sum(), 100 * h[:, 0].mean(), h[:, 1].sum()
    else:
        d = 0
        for i, n in enumerate((300, 700, 2_000)):
            d += L.go((X.RIGHT_WALLS_OTHER_RULE,), 1, n)[:, 1].sum()
            o[7 + i] = bal(L, X.RIGHT_WALLS_OTHER_RULE)
        o[16], o[19] = d, len(L.took())
    return o


def run(names, seeds, whole, save):
    jobs, E = [(w, s, t, whole) for w in names for s in seeds for t in (0, 1)], []
    with ProcessPoolExecutor(6) as ex:
        for i, e in enumerate(ex.map(one, jobs)):
            E.append(e)
            if i % 24 == 23:
                print(i + 1, "of", len(jobs), file=sys.stderr, flush=True)
                np.save(OUT / (save + "_so_far.npy"), np.array(E))
    E = np.array(E).reshape(len(names), len(seeds), 2, -1)
    E = np.where(np.isnan(E[:, :, 0]), E[:, :, 1], E[:, :, 0])
    E[:, :, 10] = E[:, :, [3, 4, 9]].mean(2)
    np.save(OUT / (save + ".npy"), E)


def table(E, names, title):
    ok = lambda x: H.show(H.interval(x)) if np.isfinite(x).all() else "-"
    for minus in [None] + names[:-1]:
        w = [i for i, n in enumerate(names) if minus is None or i > names.index(minus)]
        print(f"\n{title if minus is None else 'minus ' + minus + ', Bob by Bob':32s}" + "".join(f"{names[i]:22s}" for i in w))
        for q, name in enumerate(NAMES):
            print(f"{name:32s}" + "".join(f"{ok(E[i, :, q] - (0 if minus is None else E[names.index(minus), :, q])):22s}" for i in w))


ALL = ["soft"] + [f"{k} {d}" for k in ("SOFTENS", "GROWS") for d in DOSES]
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    what = sys.argv[1]
    if what == "dose":
        s = 4000 if sys.argv[2] == "a" else 4012
        run(ALL, range(s, s + 12), False, f"dose_{sys.argv[2]}")
    elif what == "choose":
        E = np.concatenate([np.load(OUT / f"dose_{x}.npy") for x in "ab"], 1)
        m, best = E[:, :, 10].mean(1), []
        print(f"{'24 old Bobs, 4000-4023':32s}" + "".join(f"{n:22s}" for n in ALL))
        for q, name in enumerate(NAMES):
            print(f"{name:32s}" + "".join(f"{H.show(H.interval(E[i, :, q])) if np.isfinite(E[i, :, q]).all() else '-':22s}" for i in range(len(ALL))))
        for k in ("SOFTENS", "GROWS"):
            i = [j for j, n in enumerate(ALL) if n.startswith(k)]
            best.append(ALL[i[int(m[i].argmax())]])
        k = best[1].split()[1]
        (OUT / "chosen.json").write_text(json.dumps(["soft", *best, f"hard {k}", f"spare {k}"]))
        print("\nchosen (highest mean of the three exams after 3,000 steps):", best)
    else:
        names = json.loads((OUT / "chosen.json").read_text())
        if what == "read":
            s = int(sys.argv[2])
            run(names, range(s, s + 24), True, f"read_{s}")
        else:
            for t, x in (("24 other old Bobs, 4024-4047", (4024,)), ("all 48 old Bobs", (4000, 4024))):
                table(np.concatenate([np.load(OUT / f"read_{s}.npy") for s in x], 1), names, t)
