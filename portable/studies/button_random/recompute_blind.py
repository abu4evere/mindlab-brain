"""Blind recompute of the button_random diagnosis.

Written from plan.md, the raw json files and worlds/buttons.py only. The
study's own runner, analysis and findings were not opened.

Run:  python recompute_blind.py   (writes recompute_blind_out.txt beside it)
"""

import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True

import numpy as np

HERE = Path(__file__).resolve().parent
PORTABLE = HERE.parents[1]
sys.path.insert(0, str(PORTABLE.parent))

from portable.worlds.buttons import ButtonWorld  # noqa: E402

OUT = PORTABLE / "output"
SEEDS = list(range(400, 416))
LIFE = 3000
N_BOOT = 10_000
ROLES = ["feeder", "switch", "noise", "nothing"]

LINES = []


def say(text=""):
    print(text)
    LINES.append(text)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def boot(d):
    """Mean and 95% percentile interval, resampling seeds, fresh rng(0)."""
    d = np.asarray(d, dtype=float)
    idx = np.random.default_rng(0).integers(0, len(d), size=(N_BOOT, len(d)))
    lo, hi = np.percentile(d[idx].mean(axis=1), [2.5, 97.5])
    return float(d.mean()), float(lo), float(hi)


def where(lo, hi):
    if lo > 1e-12:
        return "above 0"
    if hi < -1e-12:
        return "below 0"
    return "includes 0"


# ---------------------------------------------------------------- load
arms = {
    "BASE": [load(OUT / "curiosity_v12_check" / f"v11-real_{s}.json") for s in SEEDS],
    "FLOOR": [load(OUT / "curiosity_v12_check" / f"v11-sham_{s}.json") for s in SEEDS],
}
for a in ("calm", "try", "same"):
    arms[a.upper()] = [load(OUT / "button_random" / f"{a}_{s}.json") for s in SEEDS]
base400 = load(OUT / "button_random" / "base_400.json")
ORDER = ["BASE", "CALM", "TRY", "SAME", "FLOOR"]
PROBES = ["CALM", "TRY", "SAME", "FLOOR"]


def field(arm, key):
    """seeds x lives array"""
    return np.array([[float(l[key]) for l in d["lives"]] for d in arms[arm]])


# ---------------------------------------------------------------- checks
say("== DATA CHECKS ==")
for a in ("calm", "try", "same", "base"):
    n = len(list((OUT / "button_random").glob(f"{a}_*.json")))
    say(f"files {a}_*.json: {n}")
for a in ("v11-real", "v11-sham"):
    n = sum((OUT / "curiosity_v12_check" / f"{a}_{s}.json").exists() for s in SEEDS)
    say(f"files {a} seeds 400..415: {n}")


def has_nan(x):
    if isinstance(x, dict):
        return any(has_nan(v) for v in x.values())
    if isinstance(x, list):
        return any(has_nan(v) for v in x)
    return isinstance(x, float) and not math.isfinite(x)


def replay(land_seed, acts):
    """Press the saved buttons again; return what the world really did."""
    w = ButtonWorld()
    w.reset(land_seed)
    meals, felt, first, done = 0, 0.0, None, False
    for i, c in enumerate(acts):
        a = int(c)
        fed = w.roles[a] == "feeder" and w._lamps[w.lamp_of[a]] == 1.0
        o = w.step(a)
        if fed:
            meals += 1
            if first is None:
                first = i + 1
        felt += float(o.needs[0]) ** 2
        done = o.done
        if done:
            break
    return dict(steps=i + 1, meals=meals, first=first, felt=felt / (i + 1),
                done=done, hunger=float(o.needs[0]), roles=list(w.roles))


for name in ORDER:
    ds = arms[name]
    lives = [l for d in ds for l in d["lives"]]
    say(f"{name}: seeds as named {all(d['seed'] == s for d, s in zip(ds, SEEDS))}; "
        f"arm labels {sorted({d['arm'] for d in ds})}; "
        f"5 lives each {all(len(d['lives']) == 5 for d in ds)}; "
        f"max steps {max(l['steps'] for l in lives)}; "
        f"survived == (steps == 3000) in "
        f"{sum(bool(l['survived']) == (l['steps'] == LIFE) for l in lives)}/{len(lives)}; "
        f"NaN/inf {any(has_nan(d) for d in ds)}")

say("Replay of saved presses in ButtonWorld (lands: seed*100003 + life; SAME: + 0):")
for name in ("CALM", "TRY", "SAME", "base_400"):
    ds = [base400] if name == "base_400" else arms[name]
    c = dict(n=0, acts_len=0, roles=0, steps=0, meals=0, first_meal=0, felt=0,
             ended=0, survived=0)
    fm_off = set()
    for d in ds:
        for k, l in enumerate(d["lives"]):
            r = replay(d["seed"] * 100003 + (0 if name == "SAME" else k), l["acts"])
            c["n"] += 1
            c["acts_len"] += len(l["acts"]) == l["steps"]
            c["roles"] += r["roles"] == l["roles"]
            c["steps"] += r["steps"] == l["steps"]
            c["meals"] += r["meals"] == l["meals"]
            c["first_meal"] += r["first"] == l["first_meal"]
            if r["first"] is not None and l["first_meal"] is not None:
                fm_off.add(l["first_meal"] - r["first"])
            c["felt"] += abs(r["felt"] - l["felt_mean"]) < 1e-9
            c["ended"] += bool(r["done"])
            c["survived"] += (r["hunger"] < 1 - 1e-9) == bool(l["survived"])
    say(f"  {name}: " + ", ".join(f"{k} {v}" for k, v in c.items())
        + f"; saved first_meal minus replayed: {sorted(fm_off)}")
say("  (each count is the number of lives that agree, out of n)")

say("SAME: identical roles in all five lives: "
    f"{sum(all(l['roles'] == d['lives'][0]['roles'] for l in d['lives']) for d in arms['SAME'])}/16 seeds")
for k in ("steps", "meals", "survived", "felt_mean"):
    say(f"SAME life 1 equals BASE life 1 on {k}: "
        f"{int((field('SAME', k)[:, 0] == field('BASE', k)[:, 0]).sum())}/16 seeds")

say("base_400 against saved v11-real_400:")
for k, (x, y) in enumerate(zip(base400["lives"], arms["BASE"][0]["lives"])):
    ok = all(x[f] == y[f] for f in ("steps", "meals", "survived"))
    say(f"  life {k+1}: rerun steps {x['steps']} meals {x['meals']} survived {x['survived']} | "
        f"saved {y['steps']} {y['meals']} {y['survived']} | match {ok} | "
        f"felt_mean equal {x['felt_mean'] == y['felt_mean']}")


# ---------------------------------------------------------------- measures
def measures(arm, sel):
    st, me = field(arm, "steps")[:, sel], field(arm, "meals")[:, sel]
    fe, su = field(arm, "felt_mean")[:, sel], field(arm, "survived")[:, sel]
    return {
        "survival": su.mean(axis=1),
        "felt hunger (mean of lives)": fe.mean(axis=1),
        "meals/1000 (pooled)": 1000 * me.sum(axis=1) / st.sum(axis=1),
        # the plan does not say how lives are combined, so both ways are shown
        "felt hunger (step-weighted)": (fe * st).sum(axis=1) / st.sum(axis=1),
        "meals/1000 (mean of lives)": (1000 * me / st).mean(axis=1),
    }


BLOCKS = [("ALL 5 LIVES", slice(0, 5)), ("LIFE 1", slice(0, 1)), ("LIVES 2-5", slice(1, 5))]
for title, sel in BLOCKS:
    M = {a: measures(a, sel) for a in ORDER}
    say()
    say(f"== {title}: levels (mean over 16 seeds) ==")
    for m in M["BASE"]:
        say(f"  {m:29s}" + "  ".join(f"{a} {M[a][m].mean():.4f}" for a in ORDER))
    n = field("BASE", "steps")[:, sel].size
    say(f"  lives survived out of {n}:     "
        + "  ".join(f"{a} {int(field(a, 'survived')[:, sel].sum())}" for a in ORDER))
    say(f"== {title}: arm minus BASE, paired, mean [95%] ==")
    for a in PROBES:
        for m in M["BASE"]:
            d = M[a][m] - M["BASE"][m]
            mean, lo, hi = boot(d)
            say(f"  {a:5s} {m:29s} {mean:+.4f} [{lo:+.4f}, {hi:+.4f}] {where(lo, hi)}"
                f"  (seeds up {int((d > 1e-12).sum())}, down {int((d < -1e-12).sum())},"
                f" same {int((abs(d) <= 1e-12).sum())})")

say()
say("== VERDICTS (plan's words; survival, all 5 lives) ==")
for a in PROBES:
    lvl = field(a, "survived").mean()
    _, lo, hi = boot(field(a, "survived").mean(axis=1) - field("BASE", "survived").mean(axis=1))
    part = lo > 1e-12
    word = ("CLOSES the gap (and explains part)" if part and lvl >= 0.95 - 1e-12 else
            "EXPLAINS PART of the gap, does not close it" if part else
            "does NOT explain part of the gap")
    note = "" if a != "FLOOR" else "  [reference arm, not a probe]"
    say(f"  {a:5s} survival {lvl:.4f}, interval [{lo:+.4f}, {hi:+.4f}]: {word}{note}")

say()
say("Per-seed survival (of 5 lives):")
say("  seed   " + " ".join(f"{s}" for s in SEEDS))
for a in ORDER:
    say(f"  {a:6s} " + " ".join(f"{int(x):3d}" for x in field(a, "survived").sum(axis=1)))

# ---------------------------------------------------------------- not in the plan
say()
say("== NOT IN THE PLAN: SAME, life by life (mean over 16 seeds) ==")
S = {k: field("SAME", k) for k in ("survived", "meals", "steps", "felt_mean")}
B = {k: field("BASE", k) for k in ("survived", "meals", "steps", "felt_mean")}
for k in range(5):
    say(f"  life {k+1}: survival {S['survived'][:, k].mean():.4f}"
        f"  meals/1000 {(1000 * S['meals'][:, k] / S['steps'][:, k]).mean():.2f}"
        f"  felt {S['felt_mean'][:, k].mean():.4f}"
        f"   | BASE survival {B['survived'][:, k].mean():.4f}"
        f"  meals/1000 {(1000 * B['meals'][:, k] / B['steps'][:, k]).mean():.2f}")

say()
say("== NOT IN THE PLAN: uniform random presses on SAME's own land (3 repeats per seed) ==")
R = {k: np.zeros((16, 3)) for k in ("meals", "felt", "surv", "steps")}
for i, s in enumerate(SEEDS):
    for rep in range(3):
        rng = np.random.default_rng([20261222, s, rep])
        acts = rng.integers(0, 5, size=LIFE)
        r = replay(s * 100003, acts)
        R["meals"][i, rep] = r["meals"]
        R["steps"][i, rep] = r["steps"]
        R["felt"][i, rep] = r["felt"]
        R["surv"][i, rep] = r["hunger"] < 1 - 1e-9
rand = {
    "survival": R["surv"].mean(axis=1),
    "felt hunger": R["felt"].mean(axis=1),
    "meals/1000 (pooled)": 1000 * R["meals"].sum(axis=1) / R["steps"].sum(axis=1),
    "meals/1000 (mean of lives)": (1000 * R["meals"] / R["steps"]).mean(axis=1),
}
late = {
    "survival": S["survived"][:, 3:].mean(axis=1),
    "felt hunger": S["felt_mean"][:, 3:].mean(axis=1),
    "meals/1000 (pooled)": 1000 * S["meals"][:, 3:].sum(axis=1) / S["steps"][:, 3:].sum(axis=1),
    "meals/1000 (mean of lives)": (1000 * S["meals"][:, 3:] / S["steps"][:, 3:]).mean(axis=1),
}
for m in rand:
    d = late[m] - rand[m]
    mean, lo, hi = boot(d)
    say(f"  {m:27s} random {rand[m].mean():.4f} | SAME lives 4-5 {late[m].mean():.4f} | "
        f"difference {mean:+.4f} [{lo:+.4f}, {hi:+.4f}] {where(lo, hi)}"
        f"  (seeds up {int((d > 1e-12).sum())}, down {int((d < -1e-12).sum())})")
say("  per seed, meals/1000 pooled (random | SAME lives 4-5):")
for i, s in enumerate(SEEDS):
    say(f"    {s}: {rand['meals/1000 (pooled)'][i]:6.2f} | {late['meals/1000 (pooled)'][i]:6.2f}")

say()
say("== NOT IN THE PLAN: forced presses ==")
for a in ("CALM", "TRY", "SAME"):
    forced = field(a, "forced")
    steps = np.array([[len(l["acts"]) for l in d["lives"]] for d in arms[a]], dtype=float)
    share = forced / steps
    say(f"  {a}: forced {int(forced.sum())} of {int(steps.sum())} presses = "
        f"{forced.sum() / steps.sum():.5f}; mean over seeds "
        f"{(forced.sum(axis=1) / steps.sum(axis=1)).mean():.5f}; "
        f"per life min {share.min():.4f}, max {share.max():.4f}")
say("  Presses by the button's job, counted from acts and roles (share of all presses):")
for a in ("CALM", "TRY", "SAME"):
    c = dict.fromkeys(ROLES, 0)
    for d in arms[a]:
        for l in d["lives"]:
            for b, role in enumerate(l["roles"]):
                c[role] += l["acts"].count(str(b))
    tot = sum(c.values())
    say(f"  {a}: " + ", ".join(f"{r} {c[r] / tot:.4f}" for r in ROLES) + f" (total {tot})")

(HERE / "recompute_blind_out.txt").write_text("\n".join(LINES) + "\n", encoding="utf-8")
