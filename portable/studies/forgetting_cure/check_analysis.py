"""Does the analysis decide as the plan says? On made-up Bobs with known answers, and on practice Bobs (1900-1907); no test Bob.
  python check_analysis.py made         made-up worlds, one per ending and one per rule; the intervals counted a second way
  python check_analysis.py rehearse 6   the whole way with 8 practice Bobs: run, live again, sound, analysis; then spoiled copies of the record, each must be refused
Nothing it prints about the practice Bobs is a result."""
import contextlib
import io
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import run_cure as R  # first: it sets the threads
import analyse_cure as A

#      apples after school, after the trip, wall and bite risk after the trip (per 1,000), Button World survival (%)
TODAY = dict(s=4.1, a=1.2, wall=60, bite=80, bw=88)
GOOD = dict(s=3.8, a=2.2, wall=30, bite=60, bw=88)
NEW, BIG, NO = "NEW", "BIG", "TODAY"
CASES = [("NEW clearly better, both pass", {}, dict(a=1.8), NEW, True, True),
         ("both pass, no difference: a tie goes to the shared brain", {}, {}, BIG, True, True),
         ("both pass, BIG clearly better", {}, dict(a=2.6), BIG, True, True),
         ("BIG fails, NEW passes and is not better in apples", {}, dict(bw=70), NEW, True, False),
         ("neither passes, though NEW beats BIG", dict(bw=70), dict(a=1.2), NO, False, False),
         ("rule 1: no more apples than TODAY", dict(a=1.2, s=3.4), {}, BIG, False, True),
         ("rule 2: more apples, but no bigger share kept", dict(s=7.5, a=2.2), {}, BIG, False, True),
         ("rule 3: more walls than TODAY on average, though inside 14", dict(wall=64), {}, BIG, False, True),
         ("rule 4: more bites", dict(bite=100), {}, BIG, False, True),
         ("rule 5: school a third worse", dict(s=2.7, a=2.0), {}, BIG, False, True),
         ("rule 6: ten points fewer lives in Button World", dict(bw=78), {}, BIG, False, True),
         ("NEW keeps 85% of his apples: three quarters may be said", dict(s=3.8, a=3.23), {}, NEW, True, True),
         ("NEW keeps 75.4%, but the lower end is below 75: three quarters not allowed", dict(s=3.8, a=2.865), {}, NEW, True, True)]


def people(q, g, n):
    """n made-up Bobs of one arm."""
    out = []
    for _ in range(n):
        me, s = g.gamma(4, .25), {}
        for when, ap in (("school", q["s"]), ("after", q["a"])):
            c, b = g.poisson(150), g.poisson(80)
            s[when] = {"apples": int(g.poisson(20 * ap * me)), "lives": 20, "steps": 3000, "wall chances": int(c), "walls": int(g.binomial(c, q["wall"] / 1000)),
                       "bite chances": int(b), "bites": int(g.binomial(b, q["bite"] / 1000)), **dict.fromkeys(A.ENDS, 4)}
        n_bw = int(g.integers(5, 9))
        s |= {"home": s["after"], "home 1-3": s["after"], "home 8-10": s["after"], "class 1-3": s["school"], "class 38-40": s["school"], "bw lives": n_bw,
              "bw survived": int(g.binomial(n_bw, q["bw"] / 100)), "bw by life": [1] * 5, "bw hunger": .4, "info": {"moved": {"senses": .5}, "moments": [5000, 1000]}}
        out.append(s)
    return out


def case(i):
    name, new, big, who, six_new, six_big = CASES[i]
    q = {"today": TODAY, "new": GOOD | new, "big": GOOD | big, "small": GOOD | dict(a=1.5), "own": GOOD | dict(a=1.8), "newborn_new": GOOD, "newborn_big": GOOD, "random": dict(s=.5, a=.5, wall=300, bite=100, bw=20)}
    S = {a: people(q[a], np.random.default_rng([i, j]), 960) for j, a in enumerate(A.ARMS)}
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        got, six, say = A.main(S)
    rule = [x[2] for x in A.rules(A.Table(S), "new")]
    good = (got, six["new"], six["big"]) == (who, six_new, six_big)
    if name.startswith("rule "):  # only this one rule may fail
        good &= [k + 1 for k, x in enumerate(rule) if not x] == [int(name[5])]
    t, share = [v for k, v in say.items() if k.endswith("apples: NEW")][0], A.show(A.ci(A.Table(S)("new", "kept")), ".1f")
    good &= t == ("may be said" in name)
    good &= say["NEW is more than a bigger brain (this bigger brain, two bodies)"] == (i in (0, 4, 11, 12))
    return good, ("ok    " if good else "WRONG ") + f"{name} -> {got} | NEW's rules {''.join('+' if x else '-' for x in rule)} | NEW keeps {share}%, three quarters {t}", buf.getvalue()


def made():
    with ProcessPoolExecutor(6) as ex:
        hand = ex.submit(by_hand)
        out = list(ex.map(case, range(len(CASES))))
        print(*[x[1] for x in out], hand.result()[1], sep="\n")
    print("\nA made-up tie, as the analysis would print it:\n" + out[1][2])
    print("ALL OK" if all(x[0] for x in out) and hand.result()[0] else "SOMETHING IS WRONG")


def by_hand():
    """The same numbers counted with plain loops from the plan's words, on one made-up world."""
    n = 960
    S = {a: people(q, np.random.default_rng([99, j]), n) for j, (a, q) in enumerate({"today": TODAY, "new": GOOD}.items())}
    d, new, old = np.random.default_rng(0).integers(0, n, (10_000, n)), S["new"], S["today"]
    get = lambda P, *k: [(p[k[0]][k[1]] if len(k) > 1 else p[k[0]]) for p in P]  # noqa: E731
    c = {(w, k): get(P, *k) for w, P in (("new", new), ("old", old)) for k in (("after", "apples"), ("school", "apples"), ("after", "walls"), ("after", "wall chances"), ("bw survived",), ("bw lives",))}
    rows = []
    for draw in d[:1500]:
        draw = draw.tolist()
        s = {k: sum(v[b] for b in draw) for k, v in c.items()}
        a, z = (lambda *k: s["new", k]), (lambda *k: s["old", k])
        rows.append([a("after", "apples") / n / 20 - z("after", "apples") / n / 20, 100 * a("after", "apples") / a("school", "apples") - 100 * z("after", "apples") / z("school", "apples"),
                     1000 * a("after", "walls") / a("after", "wall chances") - 1000 * z("after", "walls") / z("after", "wall chances"),
                     100 * (a("school", "apples") - z("school", "apples")) / z("school", "apples"), 100 * a("bw survived") / a("bw lives") - 100 * z("bw survived") / z("bw lives")])
    t = A.Table(S)
    f = lambda what, when="after": (t("new", what, when) - t("today", what, when))[1:1501]  # noqa: E731
    mine = np.stack([f("apples"), f("kept"), f("wall"), 100 * f("apples", "school") / t("today", "apples", "school")[1:1501], f("world")], 1)
    good = bool(np.abs(mine - np.array(rows)).max() < 1e-9)
    return good, ("ok    " if good else "WRONG ") + "1,500 draws counted a second way, one Bob at a time, give the same numbers"


def rehearse(n):
    out = R.OUT.with_name("forgetting_cure_practice")
    R.OUT, R.SEEDS = out, range(1900, 1908)
    twice = out.with_name("forgetting_cure_practice_again")
    R.work([(a, s) for s in R.SEEDS for a in R.ARMS], n, out)
    R.work([(a, s) for s in (1900, 1903) for a in R.ARMS], n, twice)
    pick = lambda **k: A.sound(n, **({"out": out, "seeds": range(1900, 1904), "twice": twice} | k))  # noqa: E731
    lot = np.random.default_rng
    np.random.default_rng = lambda s=None: type("Lot", (), {"choice": lambda self, x, k, replace: np.array([1900, 1903])})() if s == 3 else lot(s)  # these two lived twice
    ok = [pick()]
    bad = out.with_name("forgetting_cure_practice_bad")

    def spoil(name, change):
        shutil.rmtree(bad, ignore_errors=True)
        bad.mkdir()
        for s in range(1900, 1904):
            for a in R.ARMS:
                shutil.copy(R.path(out, a, s), bad)
        change()
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            try:
                r = pick(out=bad)
            except AssertionError as e:
                r = False
                print(e)
        print("ok    " if not r else "WRONG ", "refused:", name, "|", buf.getvalue().strip().splitlines()[-1][:150])
        ok.append(not r)

    def edit(p, f):
        with np.load(p) as z:
            d = dict(z)
        f(d)
        np.savez_compressed(p, **d)

    def flip(d):
        d["moves"][1000] = (d["moves"][1000] + 1) % 3

    def nudge(d):
        d["need"][777] += .001

    def apple(d):
        d["lives"][3, 4] += 1

    def weight(d):
        d["info"] = json.dumps(json.loads(str(d["info"])) | {"weights": "0"})

    spoil("one move changed", lambda: edit(bad / "today_1901.npz", flip))
    spoil("one need changed", lambda: edit(bad / "big_1902.npz", nudge))
    spoil("one apple too many", lambda: edit(bad / "own_1901.npz", apple))
    spoil("other last weights than the second time", lambda: edit(bad / "new_1903.npz", weight))
    spoil("NEW with the school of another brain", lambda: (shutil.copy(R.path(out, "today", 1902), bad / "small_1902.npz"), edit(bad / "small_1902.npz", lambda d: d.update(info=json.dumps(json.loads(str(d["info"])) | {"arm": "small"})))))
    spoil("a missing run", lambda: (bad / "random_1901.npz").unlink())
    shutil.rmtree(bad)
    np.random.default_rng = lot
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        A.main(A.load(out, R.SEEDS, n))
    print("ok     the whole analysis ran on the practice Bobs:", len(buf.getvalue().splitlines()), "lines (not shown)")
    sec = {a: np.mean([json.loads(str(np.load(R.path(out, a, s))["info"]))["seconds"] for s in R.SEEDS]) for a in R.ARMS}
    size = sum(p.stat().st_size for p in out.glob("*.npz")) / len(R.SEEDS)
    print("seconds per run with", n, "workers:", {a: round(x) for a, x in sec.items()}, f"-> 960 Bobs in about {960 * sum(sec.values()) / n / 3600:.1f} hours, {960 * size / 1e9:.1f} GB")
    print("ALL OK" if all(ok) else "SOMETHING IS WRONG")


if __name__ == "__main__":
    made() if sys.argv[1] == "made" else rehearse(int(sys.argv[2]))
