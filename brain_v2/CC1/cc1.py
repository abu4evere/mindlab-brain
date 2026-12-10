"""CC1: the ceiling check (questions.md, CC1-frozen). Runs SCRIPT and RAND in V2-9's H world and V2-12's PN world on their
test lands; then computes the brain share in every world (home from V2-7/V2-8's saved lives).
  python cc1.py run      -> output/{WORLD}_{AGENT}.jsonl
  python cc1.py analyse  -> output/analysis.md, analysis.json"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
BV2 = HERE.parent
OUT = HERE / "output"
os.environ.setdefault("V212_OUT", str(BV2 / "V212" / "output"))
sys.path.insert(0, str(BV2 / "V212"))
import v212  # noqa: E402
import numpy as np  # noqa: E402
from v212 import W, R3, w3m, v29  # noqa: E402

LANDS = {"H": range(997001, 997051), "PN": range(995001, 995051)}
SEEDS = range(1, 17)
CC1_SEED = 20261209


def one_life(world, agent, ls):
    land, R = W.make_land(ls), R3.regrowth()
    rng = np.random.default_rng(ls)
    w = W.World(land, R)
    if agent == "SCRIPT":
        s = W.Script()
        pol = lambda w_: s.act(W.MapView(w_))
    else:
        rfx = w3m.Reflex()
        pol = lambda w_: rfx.act(w_, int(rng.integers(5)))
    meals = 0
    while not w.done():
        E0 = w.E
        w.step(pol(w))
        if hasattr(w.mod, "buf"):
            w.mod.buf.clear()
        meals += w.E > E0 + 5
    return {"land": ls, "survived": float(w.t >= W.LIFE and not w.dead), "lifespan": int(w.t),
            "meals_per_100": 100.0 * meals / max(1, w.t)}


def run():
    OUT.mkdir(exist_ok=True)
    for world in ("H", "PN"):
        for agent in ("SCRIPT", "RAND"):
            if world == "H":
                v29.configure(1, "H", bumps=False)
            else:
                v212.configure(1, "PN", bumps=False)
            path = OUT / f"{world}_{agent}.jsonl"
            with open(path, "w") as f:
                for ls in LANDS[world]:
                    f.write(json.dumps(one_life(world, agent, ls)) + "\n")
            print("done", world, agent, flush=True)


def by_land(path):
    return {json.loads(x)["land"]: json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()}


def bob_lands(files):
    """Per land, the mean survival over the seeds' files."""
    acc = {}
    for f in files:
        for ls, r in by_land(f).items():
            acc.setdefault(ls, []).append(r["survived"])
    return {ls: float(np.mean(v)) for ls, v in acc.items()}


def home():
    """V2-7 / V2-8 LIFE_TEST lives (900001-050): SCRIPT planner (no reflexes), RAND body, BEST body."""
    def lt(path, col):
        return [x["survived"] for x in json.loads(Path(path).read_text())["tests"]["LIFE_TEST"][col]]
    sc = [lt(BV2 / "V27" / "output" / f"RMW_SCRIPT_{s}.json", "planner") for s in SEEDS]
    ra = [lt(BV2 / "V27" / "output" / f"RMW_RAND_{s}.json", "body") for s in SEEDS]
    be = [lt(BV2 / "V28" / "output" / "tests" / f"RMW_BEST_{s}.json", "body") for s in SEEDS]
    return {k: np.mean(np.array(v), 0) for k, v in (("SCRIPT", sc), ("RAND", ra), ("BEST", be))}


def share(bob, rand, script):
    lands = sorted(bob)
    b, r, s = (np.array([d[ls] for ls in lands]) for d in (bob, rand, script))
    rng = np.random.default_rng(CC1_SEED)
    idx = rng.integers(0, len(lands), (10_000, len(lands)))
    den = s[idx].mean(1) - r[idx].mean(1)
    sh = np.where(den > 0, (b[idx].mean(1) - r[idx].mean(1)) / np.where(den > 0, den, 1), np.nan)
    point = (b.mean() - r.mean()) / (s.mean() - r.mean()) if s.mean() > r.mean() else float("nan")
    lo, hi = np.nanpercentile(sh, [2.5, 97.5])
    return {"bob": float(b.mean()), "rand": float(r.mean()), "script": float(s.mean()), "share": float(point),
            "lo": float(lo), "hi": float(hi)}


def verdict(x):
    return "brain is the limit" if x < 0.7 else "body/world is the limit" if x > 0.9 else "both"


def analyse():
    res = {}
    h = home()
    lands = list(range(900001, 900051))
    res["home: BEST"] = share(dict(zip(lands, h["BEST"])), dict(zip(lands, h["RAND"])), dict(zip(lands, h["SCRIPT"])))
    for world, bobs in (("H", {"BEST (frozen)": ("V29", "H_FROZEN_{s}.jsonl"), "FREE (adult learner)": ("V29", "H_FREE_{s}.jsonl")}),
                        ("PN", {"BEST (frozen)": ("V212", "PN_FROZEN_{s}.jsonl"), "STALE (adult learner)": ("V212", "PN_STALE_{s}.jsonl")})):
        sc = {ls: r["survived"] for ls, r in by_land(OUT / f"{world}_SCRIPT.jsonl").items()}
        ra = {ls: r["survived"] for ls, r in by_land(OUT / f"{world}_RAND.jsonl").items()}
        for name, (study, pat) in bobs.items():
            files = [BV2 / study / "output" / pat.format(s=s) for s in SEEDS]
            res[f"{world}: {name}"] = share(bob_lands(files), ra, sc)
        for agent in ("SCRIPT", "RAND"):
            L = list(by_land(OUT / f"{world}_{agent}.jsonl").values())
            res[f"{world}: {agent} detail"] = {"lifespan": float(np.mean([x["lifespan"] for x in L])),
                                               "meals_per_100": float(np.mean([x["meals_per_100"] for x in L]))}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# CC1 analysis: brain share = (Bob - RAND) / (SCRIPT - RAND), survival", "",
         "| world: Bob | Bob | RAND | SCRIPT | brain share [95%] | reading |", "|---|---|---|---|---|---|"]
    for k, v in res.items():
        if "share" in v:
            L.append(f"| {k} | {v['bob']:.3f} | {v['rand']:.3f} | {v['script']:.3f} | {v['share']:.2f} "
                     f"[{v['lo']:.2f}, {v['hi']:.2f}] | {verdict(v['share'])} |")
    L += [""] + [f"- {k}: lifespan {v['lifespan']:.0f}, meals per 100 steps {v['meals_per_100']:.2f}"
                 for k, v in res.items() if "detail" in k]
    (OUT / "analysis.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
