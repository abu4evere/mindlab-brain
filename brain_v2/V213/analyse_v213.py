"""V2-13's frozen analysis (questions.md, V213-frozen), written before any study data: V2-12's analysis unchanged except that
LP, BOTH and SHAM-LP are read from V2-13's output (the record signal: LP-R, BOTH-R, SHAM-R) and STALE, ERROR, FROZEN
from V2-12's output (reused, same code, seeds and machine); plus a descriptive LP-R - LP (V2-12).
V2-12's header follows.
Per seed the mean over its 50 PN test lives (lands 995001-050, reflexes on); home measures from V2-7's battery (BARE body
= fresh-land survival, BARE planner = A5s, R2 planner disturbed); paired by seed (1-16); percentile bootstrap over the
seeds, 10,000 resamples, a fresh generator seeded V212_SEED = 20261208 for every interval; 95% intervals.
  Primary 1 (the test works): noise attempts per 1,000 steps, LP - ERROR and BOTH - ERROR: upper end < 0.
  Primary 2 (learns faster): steps until the table ranks every learnable colour right (3,000 if never), LP - STALE and
    BOTH - STALE: upper end < 0.
  Primary 3 (survives better): PN survival, LP - STALE and BOTH - STALE: lower end > 0.
  No loss at home, each learning arm - FROZEN: fresh-land survival lower > -0.03; A5s and R2 lower > -0.05.
  The progress itself: LP - SHAM-LP on primaries 2 and 3.
  Secondaries: puzzle attempts, idle rest share, lifespan, never-right share, 250k/500k snapshots (PN survival).
  python analyse_v212.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
REF = HERE.parent / "V212" / "output"
NEW = ("LP", "BOTH", "SHAM-LP")


def src(arm):
    return OUT if arm in NEW else REF
SEEDS = list(range(1, 17))
V212_SEED = 20261208
TRAINED = ("STALE", "LP", "BOTH", "ERROR", "SHAM-LP")
ALL = ("FROZEN",) + TRAINED
PN_KEYS = ("survived", "noise_per_1000", "steps_to_right", "puz_per_1000", "rest_idle_share", "lifespan",
           "never_right")


def lives(path):
    seen = {}
    for x in (json.loads(y) for y in Path(path).read_text().splitlines() if y.strip()):
        seen[x["land"]] = x
    assert len(seen) == 50, (path, len(seen))
    return list(seen.values())


def pn(arm, tag=""):
    res = {k: {} for k in PN_KEYS}
    for s in SEEDS:
        L = lives(src(arm) / f"PN_{arm}_{s}{tag}.jsonl")
        for k in PN_KEYS:
            res[k][s] = float(np.mean([float(x[k]) for x in L]))
    return res


def battery(arm):
    res = {"home": {}, "A5s": {}, "R2": {}}
    for s in SEEDS:
        t = json.loads((src(arm) / "tests" / f"RMW_{arm}_{s}.json").read_text())["tests"]
        res["home"][s] = float(np.mean([x["survived"] for x in t["BARE"]["body"]]))
        res["A5s"][s] = float(np.mean([x["survived"] for x in t["BARE"]["planner"]]))
        res["R2"][s] = float(np.mean([bool(x) for x in t["R2"]["planner"]["disturbed"]]))
    return res


def diff(a, b):
    return {s: a[s] - b[s] for s in SEEDS}


def boot(d, level=95.0):
    x = np.array([d[s] for s in SEEDS])
    rng = np.random.default_rng(V212_SEED)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    a = (100.0 - level) / 2
    lo, hi = np.percentile(m, [a, 100.0 - a])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "level": level, "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def fmt(b):
    return f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['pos']}+/{b['neg']}- of {b['n']})"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    P = {a: pn(a) for a in ALL}
    bat = {a: battery(a) for a in ALL}
    res = {"means": {a: {**{k: float(np.mean(list(P[a][k].values()))) for k in PN_KEYS},
                         **{k: float(np.mean(list(bat[a][k].values()))) for k in ("home", "A5s", "R2")}} for a in ALL}}
    p1 = {f"{a} - ERROR": boot(diff(P[a]["noise_per_1000"], P["ERROR"]["noise_per_1000"])) for a in ("LP", "BOTH")}
    p2 = {f"{a} - STALE": boot(diff(P[a]["steps_to_right"], P["STALE"]["steps_to_right"])) for a in ("LP", "BOTH")}
    p3 = {f"{a} - STALE": boot(diff(P[a]["survived"], P["STALE"]["survived"])) for a in ("LP", "BOTH")}
    for d in p1.values():
        d["pass"] = d["hi"] < 0
    for d in p2.values():
        d["pass"] = d["hi"] < 0
    for d in p3.values():
        d["pass"] = d["lo"] > 0
    noloss = {}
    for a in TRAINED:
        noloss[a] = {}
        for k, margin in (("home", -0.03), ("A5s", -0.05), ("R2", -0.05)):
            b = boot(diff(bat[a][k], bat["FROZEN"][k]))
            b["pass"] = b["lo"] > margin
            noloss[a][k] = b
        noloss[a]["all"] = all(noloss[a][k]["pass"] for k in ("home", "A5s", "R2"))
    sham = {"steps_to_right LP - SHAM-LP": boot(diff(P["LP"]["steps_to_right"], P["SHAM-LP"]["steps_to_right"])),
            "survived LP - SHAM-LP": boot(diff(P["LP"]["survived"], P["SHAM-LP"]["survived"]))}
    sec = {f"{k} {a} - STALE": boot(diff(P[a][k], P["STALE"][k]))
           for k in ("puz_per_1000", "rest_idle_share", "lifespan", "never_right") for a in ("LP", "BOTH", "ERROR")}
    snaps = {}
    for a in TRAINED:
        for t in ("_snap250k", "_snap500k"):
            try:
                snaps[f"{a}{t}"] = boot(diff(pn(a, t)["survived"], P["FROZEN"]["survived"]))
            except (AssertionError, FileNotFoundError):
                pass
    v12 = {}
    for k in ("survived", "steps_to_right", "puz_per_1000", "noise_per_1000"):
        old_lp = {}
        for s_ in SEEDS:
            L = lives(REF / f"PN_LP_{s_}.jsonl")
            old_lp[s_] = float(np.mean([float(x[k]) for x in L]))
        v12[f"{k} LP-R - LP(V2-12)"] = boot(diff(P["LP"][k], old_lp))
    sec.update(v12)
    res.update(primary1=p1, primary2=p2, primary3=p3, noloss=noloss, progress_itself=sham, secondary=sec,
               snapshots=snaps)
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-13 analysis (frozen script analyse_v213.py; LP, BOTH, SHAM-LP = LP-R, BOTH-R, SHAM-R)", "",
         "| arm | PN survival | noise /1000 | steps to right | never right | puzzle /1000 | idle rest | home | A5s | R2 |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for a in ALL:
        m = res["means"][a]
        L.append(f"| {a} | {m['survived']:.3f} | {m['noise_per_1000']:.2f} | {m['steps_to_right']:.0f} | "
                 f"{m['never_right']:.3f} | {m['puz_per_1000']:.2f} | {m['rest_idle_share']:.3f} | {m['home']:.3f} | "
                 f"{m['A5s']:.3f} | {m['R2']:.3f} |")
    L += ["", "## Primary 1, the test works (noise attempts, upper end < 0)"]
    L += [f"- {k}: {fmt(v)} -> {'PASS' if v['pass'] else 'fail'}" for k, v in p1.items()]
    L += ["", "## Primary 2, learns faster (steps to right, upper end < 0)"]
    L += [f"- {k}: {fmt(v)} -> {'PASS' if v['pass'] else 'fail'}" for k, v in p2.items()]
    L += ["", "## Primary 3, survives better (PN survival, lower end > 0)"]
    L += [f"- {k}: {fmt(v)} -> {'PASS' if v['pass'] else 'fail'}" for k, v in p3.items()]
    L += ["", "## No loss at home (arm - FROZEN)"]
    for a in TRAINED:
        L.append(f"- {a}: " + "; ".join(f"{k} {fmt(noloss[a][k])} {'ok' if noloss[a][k]['pass'] else 'LOSS'}"
                                        for k in ("home", "A5s", "R2")) + f" -> {'kept' if noloss[a]['all'] else 'not kept'}")
    L += ["", "## The progress itself"] + [f"- {k}: {fmt(v)}" for k, v in sham.items()]
    L += ["", "## Secondaries"] + [f"- {k}: {fmt(v)}" for k, v in sec.items()]
    L += ["", "## Snapshots (PN survival, arm - FROZEN)"] + [f"- {k}: {fmt(v)}" for k, v in snaps.items()]
    (OUT / "analysis.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
