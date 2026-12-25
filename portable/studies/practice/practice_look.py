"""Look 20 (24 Dec 2026), the creator's idea: "i think that will be saved by itself by practicing". The more a wire is practised, the harder it gets to change (practice.py, build_core.py). The fly's cells, old numbers. Not a test, no rule.
  python practice_look.py dose            soft and four doses of hard, Bobs 4000-4023, only up to 3,000 steps away; prints which dose is chosen
  python practice_look.py read K 4024     soft, hard K, even K, the whole life; then the same with 4000 for all 48
  python practice_look.py show K
soft       the Bob we have (FLY): every wire can always be changed as easily
hard K     each change of a wire is divided by 1 + practice / K, from birth on; small K = gets hard fast
even K     the same amount of change in every array at every step, spread as in soft: he gets stiff, but no wire knows how much IT was practised. hard minus even = is it the practice of each wire, or only a slower Bob? (V2-3, Nov: slower learning did as well as protected wires)
3,000 steps at home, 6,000 behind other walls with the other rule, 1,000 at home again. Exams with learning off.
Before the first run: the dose is chosen on Bobs 4000-4023 (highest mean of the two exams, home and there, after 3,000 steps away) and read on Bobs 4024-4047.
My guesses before the first run: home after 3,000 away +20 for the chosen dose, there -10, deaths there +1; hard is not clearly better than even at home (60%); soft at home falls further after 6,000 steps away, but less than between 0 and 3,000 (85%)."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import practice as R

T, H, OUT, DOSES = R.T, R.H, R.HERE.parents[1] / "output" / "practice", (10_000, 2_000, 400, 80)
NAMES = ("home, before he moves", "home, after 1,000 away", "there, after 1,000", "home, after 3,000 away", "there, after 3,000", "home, after 6,000 away", "there, after 6,000", "mean of both after 3,000", "mean of both after 6,000",
         "hunger at home, first 3,000", "deaths at home, first 3,000", "hunger there, first 1,000", "hunger there, 1,000 to 3,000", "hunger there, 3,000 to 6,000", "deaths there, first 3,000", "deaths there, 3,000 to 6,000", "hunger, home again", "deaths, home again")


def bal(L, h):
    e = L.test_in(h)[:, 0]
    return 100 * ((e == 1).mean() - (e == 0).mean())


def one(a):
    (_, K, even), seed, whole = a
    L = R.bob(seed, K, even)
    g = L.go((0,), 0, T.GROW)
    ex, r = [bal(L, 0)], []
    for n in range(6 if whole else 3):
        r.append(L.go((T.TURNED,), 1, 1_000))
        if n in (0, 2, 5):
            ex += [bal(L, 0), bal(L, T.TURNED)]
    ex += [] if whole else [np.nan] * 2
    h, r = L.go((0,), 0, 1_000 if whole else 1), np.concatenate(r)
    r = np.concatenate([r, np.full((6_000 - len(r), r.shape[1]), np.nan)])
    ex += [(ex[3] + ex[4]) / 2, (ex[5] + ex[6]) / 2]
    return ex + [100 * g[:, 0].mean(), g[:, 1].sum()] + [100 * r[i:j, 0].mean() for i, j in ((0, 1_000), (1_000, 3_000), (3_000, 6_000))] + [r[:3_000, 1].sum(), r[3_000:, 1].sum(), 100 * h[:, 0].mean(), h[:, 1].sum()]


def table(E, ways, title):
    ok = lambda x: H.show(H.interval(x)) if np.isfinite(x).all() else "-"
    for minus in range(len(ways)):
        w = [i for i in range(len(ways)) if not minus or i > minus - 1]
        if minus > 1 and len(ways) != 3:
            break
        base = None if not minus else ways[minus - 1][0]
        print(f"\n{title if not minus else 'minus ' + base + ', Bob by Bob':32s}" + "".join(f"{ways[i][0]:22s}" for i in w))
        for q, name in enumerate(NAMES):
            print(f"{name:32s}" + "".join(f"{ok(E[i, :, q] - (E[minus - 1, :, q] if minus else 0)):22s}" for i in w))


def run(ways, first, whole):
    E = []
    with ProcessPoolExecutor(6) as ex:
        for i, e in enumerate(ex.map(one, [(w, s, whole) for w in ways for s in range(first, first + 24)])):
            E.append(e)
            if i % 24 == 23:
                print(i + 1, "of", len(ways) * 24, file=sys.stderr, flush=True)
                np.save(OUT / "so_far.npy", np.array(E, float))
    return np.array(E, float).reshape(len(ways), 24, -1)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if sys.argv[1] == "dose":
        ways = [("soft", 0, 0)] + [(f"hard {k}", k, 0) for k in DOSES]
        E = run(ways, 4000, False)
        np.save(OUT / "look20_dose.npy", E)
        table(E, ways, "24 old Bobs, 4000-4023")
        m = E[:, :, NAMES.index("mean of both after 3,000")].mean(1)
        (OUT / "chosen.txt").write_text(str(DOSES[int(m[1:].argmax())]))
        print("\nchosen dose:", DOSES[int(m[1:].argmax())], " mean of both houses after 3,000 away:", dict(zip([w[0] for w in ways], m.round(1))))
    else:
        K = int(sys.argv[2])
        ways = [("soft", 0, 0), (f"hard {K}", K, 0), (f"even {K}", K, 1)]
        f = lambda s: OUT / f"look20_{K}_{s}.npy"
        if sys.argv[1] == "read":
            s = int(sys.argv[3])
            np.save(f(s), run(ways, s, True))
            table(np.load(f(s)), ways, f"24 old Bobs from {s}")
        else:
            table(np.concatenate([np.load(f(s)) for s in (4000, 4024)], 1), ways, "all 48 old Bobs")
