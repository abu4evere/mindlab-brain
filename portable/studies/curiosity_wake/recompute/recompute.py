"""Blind recompute of the frozen test in design/portable_brain/study_curiosity_wake_frozen.md, from the raw .npz files only.

Uses nothing from the study's own analysis. Writes recompute_out.txt beside this file.  python recompute.py"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

RAW = Path("D:/mindlab/portable/output/curiosity_wake_test")
OUT = Path(__file__).resolve().parent / "recompute_out.txt"
VERS = ("stale1000", "stale300", "surprise")
ARMS = {"new": ("today",) + VERS + tuple(v + "_sham" for v in VERS) + ("random",),
        "same": ("today",) + VERS + ("random",), "snake": ("today",) + VERS + ("random",)}
SEEDS = {"new": list(range(810, 906)), "same": list(range(810, 906)), "snake": list(range(1000, 1144))}
NL = {"new": 5, "same": 5, "snake": 40}
TT = {"stale1000": 1000, "stale300": 300}
LINES = []


def say(*x):
    s = " ".join(str(v) for v in x)
    LINES.append(s)
    print(s, flush=True)


def head(s):
    say("")
    say("== " + s)


def deal(seed):
    """Button World's dealing, written again from worlds/buttons.py: roles and the switch wired to the food lamp."""
    g = np.random.default_rng([seed, 235])
    base = ["feeder", "switch", "switch", "noise", "nothing"]
    roles = [base[i] for i in g.permutation(5)]
    g.integers(6)
    return roles, int(g.choice([i for i, r in enumerate(roles) if r == "switch"]))


def pull_on_offer(rows, T):
    """Largest min(1, age/T)^2 over the actions already tried in the present situation, at every step (the sham deals out the same
    ages, so the largest is the same number for a version and for its sham rule)."""
    visits, at, out = {}, {}, np.zeros(len(rows))
    for i, (r, a) in enumerate(zip(rows[:, 2].astype(int).tolist(), rows[:, 3].astype(int).tolist())):
        v = visits.get(r, 0) + 1
        d = at.setdefault(r, {})
        if d:
            out[i] = min(1.0, (v - min(d.values())) / T) ** 2
        visits[r] = v
        d[a] = v
    return out


def oldest_pressed(rows, changed):
    """Of the changed choices: how many went to the button he had left alone longest in that situation; and how many changed at all."""
    visits, at, n = {}, {}, 0
    for r, a, c in zip(rows[:, 2].astype(int).tolist(), rows[:, 3].astype(int).tolist(), changed.tolist()):
        v = visits.get(r, 0) + 1
        d = at.setdefault(r, {})
        n += bool(c and len(d) == 5 and d[a] == min(d.values()))
        visits[r] = v
        d[a] = v
    return n


# ---------------------------------------------------------------- load + A
S, bad = {}, Counter()
first_life = {}
names = sorted(p.name for p in RAW.iterdir())
want = {f"{w}_{a}_{s}.npz" for w in ARMS for a in ARMS[w] for s in SEEDS[w]}
for w in ARMS:
    for arm in ARMS[w]:
        for s in SEEDS[w]:
            p = RAW / f"{w}_{arm}_{s}.npz"
            if not p.exists():
                bad["missing file"] += 1
                continue
            z = np.load(p)
            info, rows = json.loads(str(z["info"])), z["rows"]
            L = info["lives"]
            bad["world/arm/seed wrong"] += (info["world"], info["arm"], info["seed"]) != (w, arm, s)
            bad["number of lives wrong"] += len(L) != NL[w]
            base = arm.removesuffix("_sham")
            bad["t wrong for a stale arm"] += base in TT and info["t"] != TT[base]
            bad["q not 3"] += info["q"] != 3.0
            bad["engine not fast"] += info["engine"] != "fast"
            steps = np.array([x["steps"] for x in L])
            meals = np.array([x["meals"] for x in L])
            d = {"steps": steps, "meals": meals, "felt": np.array([x["felt_mean"] for x in L]), "alarms": info["alarms"], "mf": info["max_felt"],
                 "first": np.array([np.nan if x["first_meal"] is None else x["first_meal"] for x in L])}
            if w == "snake":
                d["apples"] = np.array([x["apples"] for x in L])
                d["death"] = np.array([x["death"] for x in L])
                d["surv"] = d["death"] == "survived"
                bad["snake: field survived true somewhere"] += any(x["survived"] for x in L)
                bad["snake: apples != meals"] += int((d["apples"] != meals).sum())
            else:
                d["surv"] = np.array([x["survived"] for x in L])
                bad["survived but steps != 3000 (lives)"] += int((d["surv"] & (steps != 3000)).sum())
                bad["dead with 3000 steps (lives)"] += int((~d["surv"] & (steps >= 3000)).sum())
                d["roles"] = [x["roles"] for x in L]
                d["switch"] = []
                for k in range(5):
                    r, sw = deal(s * 100003 + (k if w == "new" else 0))
                    bad["roles differ from my own dealing"] += r != d["roles"][k]
                    d["switch"].append(sw)
            if arm == "random":
                bad["random with rows"] += len(rows) != 0
            else:
                life = rows[:, 0].astype(int)
                bad["rows per life != steps"] += not np.array_equal(np.bincount(life, minlength=NL[w]), steps)
                chg = rows[:, 3] != rows[:, 4]
                bad["today arm: action != today's choice"] += int(chg.sum()) if arm == "today" else 0
                bad["non-finite rows"] += not np.isfinite(rows).all()
                drop = (rows[1:, 5] < rows[:-1, 5] - 1e-6) & (life[1:] == life[:-1])
                d["chg_n"] = np.bincount(life, weights=chg, minlength=NL[w])
                early = rows[:, 1] <= 210
                d["chg_early"] = np.bincount(life[early], weights=chg[early], minlength=NL[w])
                d["n_early"] = np.bincount(life[early], minlength=NL[w])
                m = np.bincount(life[1:][drop], minlength=NL[w])
                # a meal on the very last step of a life cannot be seen in the rows (need is the one before the step)
                bad["meals in rows off by more than 1 (lives)"] += int((np.abs(m - meals) > 1).sum())
                if w != "snake":
                    lamp, own, t, a = rows[:, 6] == 1, rows[:, 7].astype(int), rows[:, 1], rows[:, 3].astype(int)
                    bad["own score asked with lamp off, or not asked with lamp on"] += int(((own >= 0) != lamp).sum())
                    feeder = np.array([r.index("feeder") for r in d["roles"]])[life]
                    sw = np.array(d["switch"])[life]
                    hit, later = own == feeder, life >= 1
                    for nm, win in (("early", (t >= 21) & (t <= 210)), ("late", (t >= 1501) & (t <= 3000))):
                        k = win & lamp & later
                        d["own_" + nm] = hit[k].mean() if k.any() else np.nan
                        d["own_n_" + nm] = int(k.sum())
                    c = chg & later
                    d["to_feeder"], d["to_switch"], d["to_all"] = int((a[c] == feeder[c]).sum()), int((a[c] == sw[c]).sum()), int(c.sum())
                    n = np.bincount(a[later & early] + 5 * life[later & early], minlength=25).reshape(5, 5)[1:]
                    d["buttons_early"] = float((n > 0).sum(1).mean())
                    top = n.max(1) / np.maximum(n.sum(1), 1)
                    d["top_early"] = float(top.mean())
                    need = rows[:, 5]
                    fed = lamp & (a == feeder)
                    d["fed"] = np.bincount(life, weights=fed, minlength=5)
                    d["fed_full"] = int((fed & (need <= 0)).sum())
                    d["fed_chg"], d["fed_later"] = int((fed & c).sum()), int((fed & later).sum())
                    for nm, win in (("early", (t >= 21) & (t <= 210)), ("late", (t >= 1501) & (t <= 3000))):
                        k = win & lamp & later
                        d["act_" + nm] = (a == feeder)[k].mean() if k.any() else np.nan
                        kh = k & (need >= 0.3)
                        d["hungry_" + nm] = hit[kh].mean() if kh.any() else np.nan
                    d["lamp_on"] = lamp[later].mean()
                    if base in TT and w == "new":
                        d["oldest"] = oldest_pressed(rows, c)
                    if base in TT and w == "new":
                        o = pull_on_offer(rows, TT[base])
                        d["offer"], d["offer_big"] = float(o[later].mean()), float((o[later] > 0.5).mean())
                    if w == "new":
                        first_life[arm, s] = (rows[life == 0], info["lives"][0])
                    elif (arm, s) in first_life:
                        r0, l0 = first_life[arm, s]
                        bad["life 1 differs between new and same (Bobs with a brain)"] += not np.array_equal(r0, rows[life == 0])
            S[w, arm, s] = d

head("A. completeness")
say("files in folder", len(names), "| expected", len(want), "| missing", len(want - set(names)), "| extra", len(set(names) - want))
say("problems (count):", dict(sorted((k, int(v)) for k, v in bad.items())))


# ---------------------------------------------------------------- measures and bootstrap
def per(w, arm, f, seeds=None):
    return np.array([f(S[w, arm, s]) for s in (seeds or SEEDS[w])], dtype=float)


def sl(a, b):  # lives a..b as people count them
    return slice(a - 1, b)


def surv(a, b):
    return lambda d: d["surv"][sl(a, b)].mean()


def mpk(a, b):
    return lambda d: 1000 * d["meals"][sl(a, b)].sum() / d["steps"][sl(a, b)].sum()


def apl(a, b):
    return lambda d: d["apples"][sl(a, b)].mean()


def boot(x, base=None, level=95.0, seed=0, draws=10000):
    """Percentile interval of mean(x), or of mean(x)/mean(base) with both from the same draw."""
    i = np.random.default_rng(seed).integers(0, len(x), (draws, len(x)))
    m = x[i].mean(1)
    if base is not None:
        m = m / base[i].mean(1)
    return np.percentile(m, [(100 - level) / 2, 50 + level / 2])


def f3(x):
    return f"{x:+.3f}"


def rules(v, bs=None, sn=None, quiet=False, level1=98.33):
    t1, n1 = per("new", "today", surv(2, 5), bs), per("new", v, surv(2, 5), bs)
    lo, hi = boot(n1 - t1, level=level1)
    r1 = lo > 0
    tm, nm = per("same", "today", mpk(3, 5), bs), per("same", v, mpk(3, 5), bs)
    mlo, mhi = boot(nm - tm, tm)
    ts, ns = per("same", "today", surv(3, 5), bs), per("same", v, surv(3, 5), bs)
    slo, shi = boot(ns - ts)
    r2 = mlo > -0.15 and slo > -0.05
    ta, na = per("snake", "today", apl(21, 40), sn), per("snake", v, apl(21, 40), sn)
    alo, ahi = boot(na - ta, ta)
    r3 = alo > -0.25
    if not quiet:
        say(f"{v:10s} rule 1 survival {t1.mean():.3f} -> {n1.mean():.3f} diff {f3((n1 - t1).mean())} [{f3(lo)}, {f3(hi)}] {'PASS' if r1 else 'FAIL'}")
        say(f"{'':10s} rule 2 meals/1000 {tm.mean():.3f} -> {nm.mean():.3f} rel {f3((nm - tm).mean() / tm.mean())} [{f3(mlo)}, {f3(mhi)}];"
            f" survival {ts.mean():.3f} -> {ns.mean():.3f} diff {f3((ns - ts).mean())} [{f3(slo)}, {f3(shi)}] {'PASS' if r2 else 'FAIL'}")
        say(f"{'':10s} rule 3 apples {ta.mean():.3f} -> {na.mean():.3f} rel {f3((na - ta).mean() / ta.mean())} [{f3(alo)}, {f3(ahi)}] {'PASS' if r3 else 'FAIL'}")
    return r1, r2, r3, n1.mean()


def sham(v, bs=None, seed=0):
    x = per("new", v, surv(2, 5), bs) - per("new", v + "_sham", surv(2, 5), bs)
    return (x.mean(), *boot(x, seed=seed))


head("B. rules (new minus today, paired; rule 1 at 98.33%, rest 95%)")
res = {v: rules(v) for v in VERS}
head("C. version minus own sham, survival lives 2-5, new jobs (95%)")
shams = {v: sham(v) for v in VERS}
for v in VERS:
    m, lo, hi = shams[v]
    say(f"{v:10s} {per('new', v, surv(2, 5)).mean():.3f} vs sham {per('new', v + '_sham', surv(2, 5)).mean():.3f} diff {f3(m)} [{f3(lo)}, {f3(hi)}]",
        "BEATS SHAM" if lo > 0 else "does not beat sham")
head("D. decision rule")
ok = [v for v in VERS if all(res[v][:3])]
say("pass all three:", ok or "nobody")
if ok:
    best = max(res[v][3] for v in ok)
    equal = [v for v in VERS if v in ok and best - res[v][3] <= 0.02 + 1e-12]
    win = equal[0]
    say("best survival", f"{best:.3f}", "| within 2 points:", equal, "| winner:", win)
    say("winner beats its sham:", bool(shams[win][1] > 0), "| survival at least 95%:", bool(res[win][3] >= 0.95), f"({res[win][3]:.4f})")

# ---------------------------------------------------------------- E
head("E. levels")
for w, (a, b) in (("new", (2, 5)), ("same", (3, 5))):
    say(f"{w}: survival lives {a}-{b} [95%] | life 1 survival | meals/1000 | mean felt hunger (per step) | lives lost | median first meal, lives {a}-{b}")
    for arm in ARMS[w]:
        x = per(w, arm, surv(a, b))
        lo, hi = boot(x)
        felt = per(w, arm, lambda d: (d["felt"] * d["steps"])[sl(a, b)].sum() / d["steps"][sl(a, b)].sum())
        felt_l = per(w, arm, lambda d: d["felt"][sl(a, b)].mean())
        fm = np.concatenate([S[w, arm, s]["first"][sl(a, b)] for s in SEEDS[w]])
        say(f"  {arm:15s} {x.mean():.3f} [{lo:.3f}, {hi:.3f}] | {per(w, arm, surv(1, 1)).mean():.3f} | {per(w, arm, mpk(a, b)).mean():.3f} |"
            f" {felt.mean():.3f} (per life {felt_l.mean():.3f}) | {int(round(((1 - x) * (b - a + 1)).sum()))} of {len(x) * (b - a + 1)} |"
            f" {np.nanmedian(fm):.0f} (never: {int(np.isnan(fm).sum())})")
say("snake: apples/life 21-40 [95%] | 1-20 | wall deaths 21-40 | self | starved | survived | steps/life 21-40 | meals/1000 | felt")
for arm in ARMS["snake"]:
    x = per("snake", arm, apl(21, 40))
    lo, hi = boot(x)
    dd = np.concatenate([S["snake", arm, s]["death"][20:] for s in SEEDS["snake"]])
    felt = per("snake", arm, lambda d: (d["felt"] * d["steps"])[20:].sum() / d["steps"][20:].sum())
    say(f"  {arm:15s} {x.mean():.3f} [{lo:.3f}, {hi:.3f}] | {per('snake', arm, apl(1, 20)).mean():.3f} | " +
        " | ".join(f"{(dd == k).mean():.3f}" for k in ("wall", "self", "starved", "survived")) +
        f" | {per('snake', arm, lambda d: d['steps'][20:].mean()).mean():.1f} | {per('snake', arm, mpk(21, 40)).mean():.3f} | {felt.mean():.3f} | life 1 apples {per('snake', arm, apl(1, 1)).mean():.3f}")

# ---------------------------------------------------------------- F
head("F. share of choices that differ from today's rule, lives 2-5 (snake 2-40); alarms per 1,000 steps, ALL lives (only a total is saved)")
for w in ARMS:
    for arm in ARMS[w]:
        if arm in ("random", "today"):
            continue
        c = per(w, arm, lambda d: d["chg_n"][1:].sum() / d["steps"][1:].sum())
        e = per(w, arm, lambda d: d["chg_early"][1:].sum() / d["n_early"][1:].sum())
        al = per(w, arm, lambda d: 1000 * d["alarms"] / d["steps"].sum())
        say(f"  {w:5s} {arm:15s} changed {c.mean():.3f} (steps 1-210 of a life: {e.mean():.3f}) | alarms/1000 {al.mean():.3f}")

# ---------------------------------------------------------------- G
head("G. own scores put the food button first, lamp on, lives 2-5, new jobs (mean per Bob, then over Bobs)")
for arm in ARMS["new"]:
    if arm == "random":
        continue
    e, l = per("new", arm, lambda d: d["own_early"]), per("new", arm, lambda d: d["own_late"])
    say(f"  {arm:15s} steps 21-210: {np.nanmean(e):.3f} (n={np.isfinite(e).sum()}) | 1501-3000: {np.nanmean(l):.3f} (n={np.isfinite(l).sum()})")
T0 = {k: per("new", "today", lambda d, k=k: d["own_" + k]) for k in ("early", "late")}
for arm in VERS + tuple(v + "_sham" for v in VERS):
    o = []
    for k in ("early", "late"):
        x = per("new", arm, lambda d, k=k: d["own_" + k]) - T0[k]
        x = x[np.isfinite(x)]
        lo, hi = boot(x)
        o.append(f"{k} {f3(x.mean())} [{f3(lo)}, {f3(hi)}]")
    say(f"    {arm} minus today:", "; ".join(o))
for v in VERS:
    o = []
    for k in ("early", "late"):
        x = per("new", v, lambda d, k=k: d["own_" + k]) - per("new", v + "_sham", lambda d, k=k: d["own_" + k])
        x = x[np.isfinite(x)]
        lo, hi = boot(x)
        o.append(f"{k} {f3(x.mean())} [{f3(lo)}, {f3(hi)}]")
    say(f"    {v} minus its sham:", "; ".join(o))


# ---------------------------------------------------------------- H
def exact_p(x, unit=0.25):
    """Exact sign-flip test on the sum: all 2^n sign patterns, by adding up the distribution. Two-sided and one-sided."""
    k = np.rint(np.abs(x) / unit).astype(int)
    assert np.allclose(k * unit, np.abs(x))
    k, tot = k[k > 0], int(k.sum())
    p = np.zeros(2 * tot + 1)
    p[tot] = 1.0
    for j in k:
        p = 0.5 * (np.roll(p, j) + np.roll(p, -j))
    obs, val = int(np.rint(x.sum() / unit)), np.arange(-tot, tot + 1)
    return p[np.abs(val) >= abs(obs)].sum(), p[val >= obs].sum()


head("H. EXTRA, not in the plan")
for v in VERS:
    b = np.array([sham(v, seed=k)[1:] for k in range(1, 21)])
    x = per("new", v, surv(2, 5)) - per("new", v + "_sham", surv(2, 5))
    y = per("new", v, surv(2, 5)) - per("new", "today", surv(2, 5))
    g = np.random.default_rng(7)
    fl = np.abs((g.choice([-1.0, 1.0], (100000, len(x))) * x).mean(1)) >= abs(x.mean()) - 1e-12
    p2, p1 = exact_p(x)
    say(f"  {v}: minus sham, 20 bootstrap seeds: lower end {b[:, 0].min():+.4f}..{b[:, 0].max():+.4f}, above 0 in {(b[:, 0] > 0).sum()} of 20;"
        f" sign-flip exact p={p2:.4f} two-sided, {p1:.4f} one-sided (100,000 draws: {(fl.sum() + 1) / 100001:.4f})")
    say(f"      seeds better/equal/worse: vs today {(y > 0).sum()}/{(y == 0).sum()}/{(y < 0).sum()} (exact p={exact_p(y)[0]:.5f});"
        f" vs sham {(x > 0).sum()}/{(x == 0).sum()}/{(x < 0).sum()}")
for v in VERS:
    x = per("new", v + "_sham", surv(2, 5)) - per("new", "today", surv(2, 5))
    lo, hi = boot(x)
    say(f"  {v}_sham minus today, rule 1's measure: {f3(x.mean())} [{f3(lo)}, {f3(hi)}] (95%)")
HALF = {"PC": (list(range(810, 858)), list(range(1000, 1072))), "Azure": (list(range(858, 906)), list(range(1072, 1144)))}
for h, (bs, sn) in HALF.items():
    say(f"  {h} half:")
    for v in VERS:
        if v == "stale300":
            rules(v, bs, sn)
        else:
            r = rules(v, bs, sn, quiet=True)
            say(f"{v:10s} rules 1/2/3:", *("pass" if q else "fail" for q in r[:3]), f"survival {r[3]:.3f}")
        m, lo, hi = sham(v, bs)
        say(f"{'':10s} minus sham {f3(m)} [{f3(lo)}, {f3(hi)}]")

# ---------------------------------------------------------------- I
head("I. checks behind the holes")
say("STALE and its sham, new jobs, lives 2-5: strongest pull on offer (share of full, mean over steps) | steps with more than half | choices changed | "
    "changed choices that went to food button / its switch | buttons tried in first 210 steps | share of the most used one")
for arm in ("today", "stale1000", "stale1000_sham", "stale300", "stale300_sham", "surprise", "surprise_sham"):
    g = lambda k: per("new", arm, lambda d: d.get(k, np.nan))  # noqa: E731
    al = g("to_all").sum() or np.nan
    say(f"  {arm:15s} {g('offer').mean():.3f} | {g('offer_big').mean():.3f} | {per('new', arm, lambda d: d['chg_n'][1:].sum() / d['steps'][1:].sum()).mean():.3f} |"
        f" {g('to_feeder').sum() / al:.3f} / {g('to_switch').sum() / al:.3f} | {g('buttons_early').mean():.3f} | {g('top_early').mean():.3f}")
say("SURPRISE alarms, new jobs, total:", int(per("new", "surprise", lambda d: d["alarms"]).sum()), "| sham:",
    int(per("new", "surprise_sham", lambda d: d["alarms"]).sum()), "| steps:", int(per("new", "surprise", lambda d: d["steps"].sum()).sum()),
    int(per("new", "surprise_sham", lambda d: d["steps"].sum()).sum()))
say("survival by life, new jobs:")
for arm in ARMS["new"]:
    say(f"  {arm:15s}", *(f"{x:.3f}" for x in np.mean([S["new", arm, s]["surv"] for s in SEEDS["new"]], axis=0)))
say("survival by life, same jobs:")
for arm in ARMS["same"]:
    say(f"  {arm:15s}", *(f"{x:.3f}" for x in np.mean([S["same", arm, s]["surv"] for s in SEEDS["same"]], axis=0)))
say("versions minus random (95%): survival 2-5 new jobs; meals/1000 2-5 new jobs, relative; snake apples 21-40, relative")
for v in ("today",) + VERS:
    r = [per("new", "random", surv(2, 5)), per("new", "random", mpk(2, 5)), per("snake", "random", apl(21, 40))]
    x = [per("new", v, surv(2, 5)), per("new", v, mpk(2, 5)), per("snake", v, apl(21, 40))]
    say(f"  {v:10s}", f3((x[0] - r[0]).mean()), [f3(q) for q in boot(x[0] - r[0])], "|", f3((x[1] - r[1]).mean() / r[1].mean()),
        [f3(q) for q in boot(x[1] - r[1], r[1])], "|", f3((x[2] - r[2]).mean() / r[2].mean()))

say("SHAM DOSE: changed presses that went to the button left alone longest here (a blind pick gives 0.2):",
    {v: round(float(per("new", v, lambda d: d["oldest"]).sum() / per("new", v, lambda d: d["to_all"]).sum()), 3)
     for v in ("stale1000", "stale1000_sham", "stale300", "stale300_sham")})
say("version minus sham, other measures, new jobs lives 2-5 (95%): choices changed | meals/1000 relative | felt hunger per life")
for v in VERS:
    o = []
    for f, rel in ((lambda d: d["chg_n"][1:].sum() / d["steps"][1:].sum(), 0), (mpk(2, 5), 1), (lambda d: d["felt"][1:].mean(), 0)):
        x, y = per("new", v, f), per("new", v + "_sham", f)
        lo, hi = boot(x - y, y if rel else None)
        o.append(f"{f3((x - y).mean() / (y.mean() if rel else 1))} [{f3(lo)}, {f3(hi)}]")
    say(f"  {v:10s}", " | ".join(o))
x = per("new", "stale300", surv(2, 5)) - per("new", "stale300_sham", surv(2, 5))
m = np.concatenate([x[np.random.default_rng([5, k]).integers(0, 96, (100000, 96))].mean(1) for k in range(5)])
say(f"stale300 minus sham: {x.sum() * 4:.0f} lives of 384; share of 500,000 bootstrap means at or below 0: {(m <= 1e-12).mean():.4f} (limit .025);"
    f" exactly 0: {(np.abs(m) < 1e-12).mean():.4f}; one step of the grid is {1 / 384:.4f}; 98.33% interval {[f3(q) for q in boot(x, level=98.33)]};"
    f" normal 95% {f3(x.mean() - 1.96 * x.std(ddof=1) / 96 ** .5)}..{f3(x.mean() + 1.96 * x.std(ddof=1) / 96 ** .5)}")
j = np.flatnonzero(x > 0)
say("  leave one Bob out, bootstrap seed 0: lower end above 0 in", sum(boot(np.delete(x, k))[0] > 1e-12 for k in range(96)), "of 96; bootstrap lower ends when one better Bob is dropped:",
    f"{boot(np.delete(x, j[0]))[0]:+.4f}")
say("rule 2 survival lower ends over 20 other bootstrap seeds (limit -0.05):",
    {v: [f"{q:+.4f}" for q in (lambda z: (z.min(), z.max()))(np.array([boot(per("same", v, surv(3, 5)) - per("same", "today", surv(3, 5)), seed=k)[0] for k in range(1, 21)]))] for v in VERS})
say("rule 1 lower ends over 20 other bootstrap seeds (98.33%):",
    {v: [f"{q:+.4f}" for q in (lambda z: (z.min(), z.max()))(np.array([boot(per("new", v, surv(2, 5)) - per("new", "today", surv(2, 5)), level=98.33, seed=k)[0] for k in range(1, 21)]))] for v in VERS})
say("MEALS: a feeding at need 0 is not counted as a meal (the need does not fall). Feedings from the rows (food button with lamp on), new / same:")
for w in ("new", "same"):
    for arm in ARMS[w]:
        if arm == "random":
            continue
        fed, full, me = per(w, arm, lambda d: d["fed"].sum()).sum(), per(w, arm, lambda d: d["fed_full"]).sum(), per(w, arm, lambda d: d["meals"].sum()).sum()
        say(f"  {w:4s} {arm:15s} feedings {fed:.0f}, at need 0: {full:.0f}, counted meals {me:.0f}, unexplained {fed - full - me:.0f};"
            f" feedings that today's pull would not have pressed (lives 2-5): {per(w, arm, lambda d: d['fed_chg']).sum() / per(w, arm, lambda d: d['fed_later']).sum():.3f}")
for v in VERS:
    f = lambda d: 1000 * d["fed"][2:].sum() / d["steps"][2:].sum()  # noqa: E731
    x, y = per("same", v, f), per("same", "today", f)
    lo, hi = boot(x - y, y)
    say(f"  rule 2 with every feeding counted: {v} {y.mean():.3f} -> {x.mean():.3f} rel {f3((x - y).mean() / y.mean())} [{f3(lo)}, {f3(hi)}]")
say("G again, new jobs, lives 2-5: pressed the food button with lamp on, early | late || own scores first only when need >= 0.3, early | late (n Bobs) || lamp on, share of steps")
for arm in ARMS["new"][:-1]:
    g = lambda k: per("new", arm, lambda d: d[k])  # noqa: E731
    say(f"  {arm:15s} {np.nanmean(g('act_early')):.3f} | {np.nanmean(g('act_late')):.3f} || {np.nanmean(g('hungry_early')):.3f} ({np.isfinite(g('hungry_early')).sum()}) |"
        f" {np.nanmean(g('hungry_late')):.3f} ({np.isfinite(g('hungry_late')).sum()}) || {g('lamp_on').mean():.3f}")
say("same jobs, lives 2-5, own scores put food button first, early | late")
for arm in ARMS["same"][:-1]:
    say(f"  {arm:15s} {np.nanmean(per('same', arm, lambda d: d['own_early'])):.3f} | {np.nanmean(per('same', arm, lambda d: d['own_late'])):.3f}")
z = [(S["snake", a_, s_]["apples"] - S["snake", a_, s_]["meals"]) for a_ in ARMS["snake"] for s_ in SEEDS["snake"]]
say("snake apples minus counted meals: smallest", min(q.min() for q in z), "| lives with a difference", int(sum((q != 0).sum() for q in z)), "(rule 3 uses apples)")
mt = lambda w, a_, s_: (RAW / f"{w}_{a_}_{s_}.npz").stat().st_mtime  # noqa: E731
say("files: surprise written before its sham in", sum(mt("new", "surprise", s_) <= mt("new", "surprise_sham", s_) for s_ in SEEDS["new"]), "of 96")

say("final max_felt (full pull): median, and Bobs where it stayed 0:")
for w in ("new", "snake"):
    say(f"  {w}", {v: (round(float(np.median(per(w, v, lambda d: d["mf"]))), 3), int((per(w, v, lambda d: d["mf"]) == 0).sum())) for v in ("today",) + VERS})
say("snake: Bobs with not one changed choice in 40 lives:", {v: int((per("snake", v, lambda d: d["chg_n"].sum()) == 0).sum()) for v in VERS}, "of 144;",
    "steps per Bob, median:", {v: float(np.median(per("snake", v, lambda d: d["steps"].sum()))) for v in VERS})
say("snake, surprise rule 3 lower end over 20 other bootstrap seeds (limit -0.25):",
    "{:+.4f}..{:+.4f}".format(*(lambda z: (min(z), max(z)))([boot(per("snake", "surprise", apl(21, 40)) - per("snake", "today", apl(21, 40)), per("snake", "today", apl(21, 40)), seed=k)[0] for k in range(1, 21)])))

OUT.write_text("\n".join(LINES) + "\n", encoding="utf-8")
sys.exit(0)
