"""V2-25 analysis (frozen before the main data; questions.md, amendment A1).

Survival per seed = the share of 50 test lives alive at step 3,000. Paired by seed (1-16), bootstrap over seeds
(10,000 resamples, generator 0); a one-sided 95% lower end is the 5th percentile of the resampled means.

Primary (keeping): home survival after 1M DARK steps, FLY - DENSE, lower end > 0, AND FLY learned DARK: FLY's DARK
survival after 1M - its home brain's DARK survival >= +0.30 (mean), AND FLY - DENSE on DARK survival after 1M, lower end
> -0.10. All three: "FLY KEEPS HOME"; otherwise "NO".
Secondaries: FLY - RTOPK on keeping; FLYFS - FLY on keeping; retention curves (home and DARK survival at 0, 250k,
500k, 1M) per arm; the home learning cost (home survival of each home brain, minus DENSE's); the gate again on the main
seeds (DENSE's DARK gain and home loss); the mechanism measures from mech_v225.py when present (descriptive).

  python analyse_v225.py      -> findings_numbers.md, analysis.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
T = HERE / "output" / "test"
SEEDS = range(1, 17)
STEPS = (250, 500, 1000)
ARMS = ("DENSE", "FLY", "RTOPK", "FLYFS")
HOME = {"DENSE": "DENSE", "FLY": "FLY", "RTOPK": "RTOPK", "FLYFS": "FLY"}


def surv(world, label):
    return json.loads((T / f"{world}_{label}.json").read_text())["survival"]


def boot(x, n=10_000):
    x = np.asarray(x, float)
    g = np.random.default_rng(0)
    means = x[g.integers(0, len(x), (n, len(x)))].mean(1)
    return {"mean": float(x.mean()), "lo95_one_sided": float(np.percentile(means, 5)),
            "ci95": [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))],
            "above": int((x > 0).sum()), "below": int((x < 0).sum()), "n": len(x)}


def fmt(b):
    return (f"{b['mean']:+.3f} [one-sided lower {b['lo95_one_sided']:+.3f}; 95% {b['ci95'][0]:+.3f}, "
            f"{b['ci95'][1]:+.3f}] ({b['above']}+/{b['below']}- of {b['n']})")


def main():
    pick = HERE / "output" / "pilot" / "choice_1_2_3.json"            # A2: the decision uses the costs {1, 2, 3}
    cost = json.loads((pick if pick.exists() else HERE / "output" / "pilot" / "choice.json").read_text())["cost"]
    c = f"c{cost:g}"
    S = list(SEEDS)
    home0 = {a: np.array([surv("HOME", f"{HOME[a]}_home_{c}_{s}") for s in S]) for a in ARMS}
    dark0 = {a: np.array([surv("DARK", f"{HOME[a]}_home_{c}_{s}") for s in S]) for a in ARMS}
    homek = {(a, k): np.array([surv("HOME", f"{a}_{c}_{s}_{k}k") for s in S]) for a in ARMS for k in STEPS}
    darkk = {(a, k): np.array([surv("DARK", f"{a}_{c}_{s}_{k}k") for s in S]) for a in ARMS for k in STEPS}

    keep = boot(homek[("FLY", 1000)] - homek[("DENSE", 1000)])
    fly_gain = float(darkk[("FLY", 1000)].mean() - dark0["FLY"].mean())
    dark_diff = boot(darkk[("FLY", 1000)] - darkk[("DENSE", 1000)])
    verdict = keep["lo95_one_sided"] > 0 and fly_gain >= 0.30 and dark_diff["lo95_one_sided"] > -0.10
    res = {"cost": cost, "verdict": "FLY KEEPS HOME" if verdict else "NO",
           "primary": {"keep FLY-DENSE (home after DARK 1M)": keep, "FLY DARK gain": fly_gain,
                       "FLY-DENSE DARK survival 1M": dark_diff},
           "secondary": {
               "keep FLY-RTOPK": boot(homek[("FLY", 1000)] - homek[("RTOPK", 1000)]),
               "keep FLYFS-FLY": boot(homek[("FLYFS", 1000)] - homek[("FLY", 1000)]),
               "home learning cost FLY-DENSE": boot(home0["FLY"] - home0["DENSE"]),
               "home learning cost RTOPK-DENSE": boot(home0["RTOPK"] - home0["DENSE"]),
               "gate on main seeds: DENSE DARK gain": float(darkk[("DENSE", 1000)].mean() - dark0["DENSE"].mean()),
               "gate on main seeds: DENSE home loss": float(home0["DENSE"].mean() - homek[("DENSE", 1000)].mean())},
           "curves": {a: {"home": [float(home0[a].mean())] + [float(homek[(a, k)].mean()) for k in STEPS],
                          "dark": [float(dark0[a].mean())] + [float(darkk[(a, k)].mean()) for k in STEPS]}
                      for a in ARMS}}
    mech = HERE / "output" / "mech.json"
    if mech.exists():
        res["mechanism"] = json.loads(mech.read_text())
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-25 analysis (frozen script)", "", f"DARK cost {cost:g} (the pilot's choice). Seeds 1-16, 50 lives per test.",
         "", f"**VERDICT: {res['verdict']}**", "",
         f"- keeping (home survival after DARK 1M), FLY - DENSE: {fmt(keep)}",
         f"- FLY's DARK gain (after 1M - its home brain): {fly_gain:+.3f} (needs >= +0.30)",
         f"- DARK survival after 1M, FLY - DENSE: {fmt(dark_diff)} (lower end needs > -0.10)", "", "## Secondaries"]
    for k, v in res["secondary"].items():
        L.append(f"- {k}: {fmt(v) if isinstance(v, dict) else f'{v:+.3f}'}")
    L += ["", "## Curves (means; home brain, 250k, 500k, 1M)", "", "| arm | home survival | DARK survival |",
          "|---|---|---|"]
    for a in ARMS:
        cv = res["curves"][a]
        L.append(f"| {a} | {' / '.join(f'{x:.2f}' for x in cv['home'])} | {' / '.join(f'{x:.2f}' for x in cv['dark'])} |")
    if "mechanism" in res:
        L += ["", "## Mechanism (descriptive)", "", "```", json.dumps(res["mechanism"], indent=1), "```"]
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
