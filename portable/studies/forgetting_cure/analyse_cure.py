"""The analysis of "the cure for forgetting" (design/portable_brain/study_forgetting_cure_frozen.md). Written and committed before any test Bob is born.

  python analyse_cure.py sound 6    is the record sound? every saved move played again, 24 Bobs who lived twice, NEW and SMALL with the same school
  python analyse_cure.py            the six rules, who becomes Bob, what we may say, and what is told beside (only after `sound` said yes)

Every interval draws whole Bobs 10,000 times (`default_rng(0)`), the same Bobs in both arms; every share and risk is worked out anew in each draw."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "forgetting_cure"
SEEDS = range(3000, 3960)
OLD, NEWBORN = ("today", "new", "big", "small", "own", "random"), ("newborn_new", "newborn_big")
ARMS = ("today", "new", "big", "small", "own") + NEWBORN + ("random",)
ENDS = ("survived", "starved", "wall", "self", "full")
WALL, SELF = 1, 2
DEATH, SCHOOL_LIMIT, WORLD_LIMIT = 14.0, -25.0, -5.0  # crashes per 1,000 chances; % of today's school apples; points of survival


# ---------------------------------------------------------------- one run
def summary(p):
    """What one run says, counted from its lives and moves. The first 2 boards of an exam do not count."""
    with np.load(p) as f:
        L, a, F, need = f["lives"], f["moves"].astype(int), f["fate"], f["need"]
        info = json.loads(str(f["info"]))
    assert len(a) == L[:, 2].sum() == len(F) == len(need), p
    part, life = np.repeat(L[:, 0], L[:, 2]), np.repeat(L[:, 1], L[:, 2])
    out = {"info": info, "lives": np.bincount(L[:, 0], minlength=5), "trip": int(L[L[:, 0] == 2, 2].sum())}

    def snake(which, first=0, last=10**6):
        l, r = (L[:, 0] == which) & (L[:, 1] >= first) & (L[:, 1] <= last), (part == which) & (life >= first) & (life <= last)
        G, b, s = F[r], a[r], {}
        did = G[np.arange(len(G)), b]
        for name, plural, kind in (("wall", "walls", WALL), ("bite", "bites", SELF)):
            chance = (G == kind).any(1) & (G == 0).any(1)
            s[name + " chances"], s[plural] = int(chance.sum()), int((chance & (did == kind)).sum())
        s |= {"apples": int(L[l, 4].sum()), "steps": int(L[l, 2].sum()), "lives": int(l.sum())}
        return s | {e: int((L[l, 3] == i).sum()) for i, e in enumerate(ENDS)}

    if out["lives"][1]:
        out["school"], out["after"] = snake(1, 2), snake(3, 2)
        out["home"], out["home 1-3"], out["home 8-10"] = snake(4), snake(4, 0, 2), snake(4, 7, 9)
    if out["lives"][0]:
        out["class 1-3"], out["class 38-40"] = snake(0, 0, 2), snake(0, 37, 39)
    B = L[L[:, 0] == 2]
    out |= {"bw lives": len(B), "bw survived": int((B[:, 3] == 0).sum()), "bw by life": [int(B[k, 3] == 0) if k < len(B) else 0 for k in range(5)], "bw hunger": float(need[part == 2].mean())}
    return out


def replay(p):
    """The saved moves played again in the worlds, with an own look at what each move would do: the same lives, needs and fates?"""
    with np.load(p) as f:
        L, a, F, need = f["lives"], f["moves"], f["fate"], f["need"]
        seed = json.loads(str(f["info"]))["seed"]
    snake, buttons, i = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld(), 0
    for part, k, n, end, apples in L.tolist():
        w = buttons if part == 2 else snake
        o = w.reset(seed * 100 + k if part == 0 else (1 if part == 2 else 3 if part == 4 else 2) * 100_000_000 + seed * 1000 + k)
        for j in range(n):
            if o.done or np.float32(o.needs[0]) != need[i]:
                return False
            if part == 2:
                look = [9, 9, 9]
            else:
                (r, c), d, look = w.snake[0], ((-1, 0), (0, 1), (1, 0), (0, -1)), []
                for turn in (3, 0, 1):
                    y, x = r + d[(w.heading + turn) % 4][0], c + d[(w.heading + turn) % 4][1]
                    inside, food = 0 <= y < 10 and 0 <= x < 10, (y, x) in w.apples
                    look.append(1 if not inside else 2 if (y, x) in w.snake and (food or (y, x) != w.snake[-1]) else 0)
            if look != F[i].tolist():
                return False
            o, i = w.step(int(a[i])), i + 1
        said = ("starved" if o.needs[0] >= 1 - 1e-9 else "survived") if part == 2 else w.death_reason
        if not o.done or said != ENDS[end] or (part != 2 and w.apples_eaten != apples):
            return False
    return i == len(a)


def one(job):
    arm, seed, out = job
    s = summary(Path(out) / f"{arm}_{seed}.npz")
    n = s["lives"].tolist()
    want = [0 if arm in NEWBORN + ("random",) else 40, 0 if arm in NEWBORN else 22, n[2], 0 if arm in NEWBORN else 22, 0 if arm in NEWBORN else 10]
    assert (s["info"]["arm"], s["info"]["seed"], n) == (arm, seed, want) and s["trip"] >= 15_000, (arm, seed, n)
    return s


def load(out=OUT, seeds=SEEDS, n=6):
    """Every run of every Bob; a missing or strange one stops here."""
    missing = [f"{a}_{s}" for s in seeds for a in ARMS if not (Path(out) / f"{a}_{s}.npz").exists()]
    assert not missing, f"{len(missing)} runs are missing, such as {missing[:3]}: no analysis before every Bob is done"
    jobs = [(a, s, str(out)) for a in ARMS for s in seeds]
    with ProcessPoolExecutor(n) as ex:
        S = list(ex.map(one, jobs, chunksize=40))
    k = len(seeds)
    return {a: S[i * k:(i + 1) * k] for i, a in enumerate(ARMS)}


# ---------------------------------------------------------------- numbers and intervals
class Table:
    """`table(arm, number)` = the measured value and its 10,000 draws. Bobs are drawn whole, the same ones for every arm."""
    def __init__(self, S):
        self.S, self.n, self.made = S, len(next(iter(S.values()))), {}
        d = np.random.default_rng(0).integers(0, self.n, (10_000, self.n))
        self.W = np.stack([np.bincount(x, minlength=self.n) for x in d]).astype(float)

    def total(self, arm, *keys):
        """The sum over Bobs of one count: measured, then in every draw."""
        x = np.array([s[keys[0]] if len(keys) == 1 else s[keys[0]][keys[1]] for s in self.S[arm]], float)
        return np.concatenate([[x.sum()], self.W @ x])

    def __call__(self, arm, what, when="after"):
        k = arm, what, when
        if k not in self.made:
            t = lambda *q: self.total(arm, *q)  # noqa: E731
            with np.errstate(all="ignore"):
                self.made[k] = {"apples": lambda: t(when, "apples") / t(when, "lives"),
                                "kept": lambda: 100 * t("after", "apples") / t("school", "apples"),
                                "wall": lambda: 1000 * t(when, "walls") / t(when, "wall chances"),
                                "bite": lambda: 1000 * t(when, "bites") / t(when, "bite chances"),
                                "apples per 100 steps": lambda: 100 * t(when, "apples") / t(when, "steps"),
                                "world": lambda: 100 * t("bw survived") / t("bw lives")}[what]()
        return self.made[k]


def ci(x):
    """Measured value, lower end, upper end."""
    lo, hi = np.percentile(x[1:], [2.5, 97.5])
    return float(x[0]), float(lo), float(hi)


def show(v, f="+.2f"):
    return f"{v[0]:{f}} [{v[1]:{f}}, {v[2]:{f}}]"


def rules(t, a):
    """The six rules for candidate a against TODAY: name, measured value and interval, passed or not."""
    d = lambda what, when="after": ci(t(a, what, when) - t("today", what, when))  # noqa: E731
    ap, kept, wall, bite, world = d("apples"), d("kept"), d("wall"), d("bite"), d("world")
    school = ci(100 * (t(a, "apples", "school") - t("today", "apples", "school")) / t("today", "apples", "school"))
    return [("1 he eats more after the trip (apples per life)", ap, ap[1] > 0, "+.2f"),
            ("2 he forgets less (points of the share kept)", kept, kept[1] > 0, "+.1f"),
            ("3 not bought with walls (per 1,000 chances)", wall, wall[0] <= 0 and wall[2] < DEATH, "+.1f"),
            ("4 not bought with bites (per 1,000 chances)", bite, bite[0] <= 0 and bite[2] < DEATH, "+.1f"),
            ("5 a limited price in school (% of TODAY's apples)", school, school[1] > SCHOOL_LIMIT, "+.1f"),
            ("6 a small price in the new world (points of lives survived)", world, world[1] > WORLD_LIMIT, "+.1f")]


def decide(t):
    """The six rules for both candidates, who becomes Bob, and the sentences we may say."""
    R = {a: rules(t, a) for a in ("new", "big")}
    six = {a: all(x[2] for x in r) for a, r in R.items()}
    minus = {z: ci(t("new", "apples") - t(z, "apples")) for z in ("big", "small", "own")}
    beats = minus["big"][1] > 0
    who = "NEW" if six["new"] and (beats or not six["big"]) else "BIG" if six["big"] else "TODAY"
    say = {"NEW is more than a bigger brain (this bigger brain, two bodies)": beats,
           "own predictor and scorer for each body help him keep Snake, beside refreshed memories (told together with NEW minus BIG)": minus["small"][1] > 0,
           "refreshing helps, when each body has its own know-how": minus["own"][1] > 0,
           "a bigger shared brain with refreshed memories forgets less": R["big"][0][2] and R["big"][1][2],
           "he keeps at least three quarters of his school apples: NEW": ci(t("new", "kept"))[1] > 75,
           "he keeps at least three quarters of his school apples: BIG": ci(t("big", "kept"))[1] > 75}
    return R, six, minus, who, say


def main(S):
    t = Table(S)
    R, six, minus, who, say = decide(t)
    N = {a: a.upper().replace("_", " ") for a in ARMS}
    print(f"{t.n} Bobs, {len(ARMS)} arms; in brackets 95% intervals")
    print("\nTHE SIX RULES, each candidate minus TODAY")
    for a in R:
        for name, v, ok, f in R[a]:
            print(f"  {N[a]}  {name:62s} {show(v, f):28s} {'passed' if ok else 'NOT PASSED'}")
        print(f"  {N[a]}  {'all six passed' if six[a] else 'NOT all six'}")
    print("\nNEW MINUS THE OTHERS, apples after the trip:", " | ".join(f"minus {N[z]} {show(v)}" for z, v in minus.items()))
    print(f"\nWHO BECOMES BOB: {dict(NEW='NEW', BIG='BIG', TODAY='he stays as he is today')[who]}"
          + (" (NEW does not clearly beat BIG: a choice for the simpler brain, not a proof that the two are equal)" if who == "BIG" and six["new"] else ""))
    print("\nWHAT WE MAY SAY")
    for k, ok in say.items():
        print(f"  {'yes' if ok else 'NO '} {k}")
    print("\nBESIDE THE RULES (told only)")
    for when, name in (("school", "exam after school"), ("after", "exam after the trip"), ("home", "10 lives at home"), ("home 1-3", "home, lives 1-3"), ("home 8-10", "home, lives 8-10")):
        print(f"  {name}: apples per life | per 100 steps | walls per 1,000 chances (chances per Bob) | bites (chances per Bob) | lives ended")
        for a in OLD:
            c = {k: t.total(a, when, k)[0] / t.n for k in ("wall chances", "bite chances")}
            e = [t.total(a, when, k)[0] / t.total(a, when, "lives")[0] for k in ENDS]
            print(f"    {N[a]:7s} {show(ci(t(a, 'apples', when)), '.2f'):20s} | {t(a, 'apples per 100 steps', when)[0]:4.2f} | {show(ci(t(a, 'wall', when)), '.1f'):22s} ({c['wall chances']:.0f}) | {show(ci(t(a, 'bite', when)), '.1f'):24s} ({c['bite chances']:.0f}) | "
                  + ", ".join(f"{k} {x:.0%}" for k, x in zip(ENDS, e) if x))
    print("  share of his own school apples kept: " + " | ".join(f"{N[a]} {show(ci(t(a, 'kept')), '.1f')}%" for a in OLD[:-1]))
    print("  school, lives 1-3 -> 38-40, apples: " + " | ".join(f"{N[a]} {t(a, 'apples', 'class 1-3')[0]:.2f} -> {t(a, 'apples', 'class 38-40')[0]:.2f}" for a in OLD[:-1]))
    print("  Button World: lives survived | in life 1, 2, 3, 4, 5 | mean hunger")
    for a in ARMS:
        by = np.mean([s["bw by life"] for s in S[a]], 0)
        print(f"    {N[a]:11s} {show(ci(t(a, 'world')), '.1f'):20s}% | " + " ".join(f"{x:.0%}" for x in by) + f" | {np.mean([s['bw hunger'] for s in S[a]]):.2f}")
    print("  an old brain in a new world, points of lives survived: " + " | ".join(f"{N[a]} minus {N[z]} {show(ci(t(a, 'world') - t(z, 'world')), '+.1f')}" for a, z in (("new", "newborn_new"), ("big", "newborn_big"), ("today", "random"), ("new", "random"), ("big", "random"))))
    print("  apples after the trip minus RANDOM: " + " | ".join(f"{N[a]} {show(ci(t(a, 'apples') - t('random', 'apples')))}" for a in OLD[:-1]))
    print("  how far each part moved during the trip (share of its size): " + " | ".join(f"{N[a]} " + ", ".join(f"{k} {np.mean([s['info']['moved'][k] for s in S[a]]):.2f}" for k in S[a][0]["info"]["moved"]) for a in OLD[:-1]))
    print("  school moments still in his memory after the trip: " + " | ".join(f"{N[a]} {np.mean([s['info']['moments'][1] / s['info']['moments'][0] for s in S[a]]):.0%}" for a in OLD[:-1]))
    return who, six, say


# ---------------------------------------------------------------- is the record sound?
def head(p):
    """School and first exam of one run: every life and every move."""
    with np.load(p) as f:
        n = f["lives"][:, 0] < 2
        k = f["lives"][n, 2].sum()
        return f["lives"][n].tobytes(), f["moves"][:k].tobytes()


def check(job):
    arm, seed, out, twice = job
    p, bad = Path(out) / f"{arm}_{seed}.npz", []
    if not replay(p):
        bad.append(f"{arm} {seed}: played again it is not the same")
    if arm == "new" and head(p) != head(Path(out) / f"small_{seed}.npz"):
        bad.append(f"{seed}: NEW and SMALL did not have the same school and first exam")
    if twice:
        with np.load(p) as x, np.load(Path(twice) / p.name) as y:
            i, j = (json.loads(str(f["info"])) for f in (x, y))
            if not all(np.array_equal(x[k], y[k]) for k in ("lives", "moves", "need", "fate")) or {**i, "seconds": 0} != {**j, "seconds": 0}:
                bad.append(f"{arm} {seed}: lived a second time he is not the same")
    return bad


def sound(n, out=OUT, seeds=SEEDS, twice=None):
    load(out, seeds, n)
    lot = np.random.default_rng(3).choice(np.array(seeds), min(24, len(seeds)), replace=False).tolist()
    twice = twice or Path(out).with_name("forgetting_cure_again")
    with ProcessPoolExecutor(n) as ex:
        bad = sum(ex.map(check, [(a, s, str(out), str(twice) if s in lot else None) for s in seeds for a in ARMS], chunksize=20), [])
    (Path(out) / "sound.json").write_text(json.dumps({"ok": not bad, "runs": len(seeds) * len(ARMS), "twice": sorted(lot), "bad": bad}))
    print("THE RECORD IS SOUND" if not bad else f"NOT SOUND, no analysis: {len(bad)} faults", *bad[:20], sep="\n")
    return not bad


if __name__ == "__main__":
    if sys.argv[1:2] == ["sound"]:
        sound(int(sys.argv[2]))
    else:
        s = json.loads((OUT / "sound.json").read_text()) if (OUT / "sound.json").exists() else {}
        assert s.get("ok") and s["runs"] == len(SEEDS) * len(ARMS), "first `python analyse_cure.py sound 6`; it must say that the record is sound"
        main(load())
