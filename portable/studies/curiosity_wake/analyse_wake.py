"""The test's analysis (design/portable_brain/study_curiosity_wake_frozen.md, "The test"). Committed before any test run.
python analyse_wake.py [DIR]

Per seed, then a paired 10,000-draw bootstrap over seeds (`default_rng(0)`). A relative change is the mean difference divided by
TODAY's mean, both from the same draw."""
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "D:/mindlab/portable/output/curiosity_wake_test")
SEEDS = {"new": range(810, 906), "same": range(810, 906), "snake": range(1000, 1144)}
LIVES = {"new": 5, "same": 5, "snake": 40}
VERSIONS = ("stale1000", "stale300", "surprise")  # also the order among equals: cheapest and simplest first
ARMS = {"new": ("today", *VERSIONS, *(v + "_sham" for v in VERSIONS), "random"), "same": ("today", *VERSIONS, "random"),
        "snake": ("today", *VERSIONS, "random")}
SETTING = {"stale1000": ("t", 1000), "stale300": ("t", 300), "surprise": ("q", 3.0)}


def load(out=OUT):
    D = {}
    for w, arms in ARMS.items():
        for arm in arms:
            for s in SEEDS[w]:
                f = np.load(out / f"{w}_{arm}_{s}.npz")
                info = json.loads(str(f["info"]))
                assert (info["world"], info["arm"], info["seed"], len(info["lives"])) == (w, arm, s, LIVES[w]), (w, arm, s)
                key, value = SETTING.get(arm.removesuffix("_sham"), ("seed", s))
                assert info[key] == value and info["engine"] == "fast", (w, arm, s, key, info[key])
                D[w, arm, s] = (info, f["rows"])
    return D


def boot(x, base=None, level=95.0):
    """Mean of x (or mean x / mean base) with its percentile interval over seeds."""
    x = np.asarray(x, float)
    i = np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))
    m, point = x[i].mean(1), x.mean()
    if base is not None:
        base = np.asarray(base, float)
        m, point = m / base[i].mean(1), point / base.mean()
    lo, hi = np.percentile(m, [(100 - level) / 2, 100 - (100 - level) / 2])
    return float(point), float(lo), float(hi)


def survival(info, lives):
    return float(np.mean([info["lives"][k]["survived"] for k in lives]))


def meals(info, lives):
    L = [info["lives"][k] for k in lives]
    return 1000.0 * sum(x["meals"] for x in L) / sum(x["steps"] for x in L)


def apples(info, lives):
    return float(np.mean([info["lives"][k]["apples"] for k in lives]))


def relearned(info, R, lo, hi):
    """Lives 2-5, steps lo..hi with the food lamp on: how often his own scores, without the pull, put the new food button first."""
    hit = []
    for k in range(1, 5):
        L = R[(R[:, 0] == k) & (R[:, 1] >= lo) & (R[:, 1] <= hi) & (R[:, 7] >= 0)]
        hit += list(L[:, 7] == info["lives"][k]["roles"].index("feeder"))
    return float(np.mean(hit)) if hit else np.nan


def woke_by_age_from_before(R):
    """Of the choices the rule changed in steps 1-210 of lives 2-5: the share on a button he last tried there in an earlier life."""
    last, n, old = {}, 0, 0
    for k, t, r, a, today, *_ in R:
        if k >= 1 and t <= 210 and a != today:
            n, old = n + 1, old + (last.get((r, a), k) < k)
        last[(r, a)] = k
    return n, old


def col(D, w, arm, f):
    return np.array([f(D[w, arm, s][0]) for s in SEEDS[w]])


def rules(D, arm):
    late, old = range(1, 5), range(2, 5)
    s = lambda w, a, L: col(D, w, a, lambda i: survival(i, L))
    m = lambda a: col(D, "same", a, lambda i: meals(i, old))
    p = lambda a: col(D, "snake", a, lambda i: apples(i, range(20, 40)))
    return {"1 new jobs, survival lives 2-5": (boot(s("new", arm, late) - s("new", "today", late), level=100 - 5 / 3), 0.0),
            "2a same jobs, meals lives 3-5 (relative)": (boot(m(arm) - m("today"), m("today")), -0.15),
            "2b same jobs, survival lives 3-5": (boot(s("same", arm, old) - s("same", "today", old)), -0.05),
            "3 Snake, apples lives 21-40 (relative)": (boot(p(arm) - p("today"), p("today")), -0.25)}


def decide(D):
    passed, best = {}, {}
    for arm in VERSIONS:
        r = rules(D, arm)
        passed[arm], best[arm] = all(v[1] > limit for v, limit in r.values()), r["1 new jobs, survival lives 2-5"][0][0]
        for name, (v, limit) in r.items():
            print(f"  {arm:10s} {name:42s} {v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]  needs > {limit:+.2f}: {'PASS' if v[1] > limit else 'FAIL'}")
    ok = [a for a in VERSIONS if passed[a]]  # of the versions that pass: the first within 2 points of the best survival
    win = next((a for a in ok if best[a] >= max(best[b] for b in ok) - 0.02 - 1e-9), None)
    sham = {}
    for arm in VERSIONS:
        f = lambda i: survival(i, range(1, 5))
        v = boot(col(D, "new", arm, f) - col(D, "new", arm + "_sham", f))
        sham[arm] = v[1] > 0
        print(f"  {arm:10s} minus its sham, survival lives 2-5: {v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]")
    if win is None:
        print("-> no version passes all three rules: not adopted")
    elif not sham[win]:
        print(f"-> {win} passes all rules but does not beat its sham: only 'an extra push helps'; back to the creator, nothing adopted")
    else:
        print(f"-> {win} passes all rules and beats its sham: adopted")
    return win, passed, sham


def main():
    D = load()
    print("RULES"); decide(D)
    print("\nLEVELS (mean over seeds)")
    for w, arms in ARMS.items():
        for arm in arms:
            I = [D[w, arm, s][0] for s in SEEDS[w]]
            if w == "snake":
                walls = np.mean([x["death"] == "wall" for i in I for x in i["lives"][20:]])
                print(f"  snake {arm:15s} apples per life, lives 21-40 {np.mean([apples(i, range(20, 40)) for i in I]):5.2f} | lives 1-20 "
                      f"{np.mean([apples(i, range(20)) for i in I]):5.2f} | lives ending at a wall {walls:.1%} | {sorted({str(x['death']) for i in I for x in i['lives']})}")
                continue
            late = range(1, 5) if w == "new" else range(2, 5)
            v = boot([survival(i, late) for i in I])
            firsts = [x["first_meal"] for i in I for x in i["lives"][1:]]
            print(f"  {w:5s} {arm:15s} survival lives {late[0] + 1}-5 {v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}] | life 1 {np.mean([survival(i, [0]) for i in I]):.3f} | "
                  f"meals per 1,000 steps {np.mean([meals(i, late) for i in I]):5.1f} | felt hunger {np.mean([i['lives'][k]['felt_mean'] for i in I for k in late]):.3f} | "
                  f"first meal, median step {np.median([f or 10**9 for f in firsts]):.0f}, none in {np.mean([f is None for f in firsts]):.1%}")
    print("\nWHAT THE RULES DID (lives 2-5)")
    for w in ("new", "same", "snake"):
        for arm in ARMS[w][1:-1]:
            ch, alarms, ruts, press = [], [], [], []
            for s in SEEDS[w]:
                info, R = D[w, arm, s]
                L = R[R[:, 0] >= 1]
                ch.append(np.mean(L[:, 3] != L[:, 4])); alarms.append(1000 * info["alarms"] / len(R))
                if w == "new":
                    for k in range(1, 5):
                        f = info["lives"][k]["roles"].index("feeder")
                        press += list(L[(L[:, 0] == k) & (L[:, 3] != L[:, 4]), 3] == f)
            print(f"  {w:5s} {arm:15s} choices changed {np.mean(ch):.1%} | alarms per 1,000 steps {np.mean(alarms):.2f}"
                  + (f" | changed choices that press the new food button {np.mean(press):.1%}" if press else ""))
    print("\nRELEARNED, OR ONLY MORE RANDOM? (new jobs: his own scores put the new food button first, food lamp on)")
    for arm in ARMS["new"][:-1]:
        early, late = ([relearned(*D["new", arm, s], a, b) for s in SEEDS["new"]] for a, b in ((21, 210), (1501, 3000)))
        print(f"  {arm:15s} steps 21-210 {np.nanmean(early):.1%} (n {np.sum(~np.isnan(early))}) | steps 1,501-3,000 {np.nanmean(late):.1%} (n {np.sum(~np.isnan(late))})")
    print("\nONE-BUTTON RUTS (new jobs, lives 2-5 he lost: one button at least 96 times in the last 100)")
    for arm in ARMS["new"][:-1]:
        lost = [(D["new", arm, s][1], k) for s in SEEDS["new"] for k in range(1, 5) if not D["new", arm, s][0]["lives"][k]["survived"]]
        rut = [np.bincount(R[R[:, 0] == k][-100:, 3].astype(int)).max() >= 96 for R, k in lost]
        print(f"  {arm:15s} lost lives {len(lost)}, in a rut {sum(rut)}")
    print("\nWOKEN BY OLD AGES (new jobs, steps 1-210 of lives 2-5)")
    for arm in ("stale1000", "stale300"):
        n, old = np.sum([woke_by_age_from_before(D["new", arm, s][1]) for s in SEEDS["new"]], 0)
        print(f"  {arm}: {old} of {n} changed choices were on a button last tried there before this life")


if __name__ == "__main__":
    main()
