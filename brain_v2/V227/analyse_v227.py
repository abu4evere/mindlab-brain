"""V2-27 analysis (frozen before data; questions.md, amendment A1).

Per seed (1-16): the mean over its 50 test lives of each rate (per 1,000 living steps). Paired by seed; percentile
bootstrap (10,000, default_rng(0)); one-sided p = share of resampled means >= 0 for "fewer" contrasts (we test HURT −
TODAY < 0). PRIMARY: poison bites per 1,000 and trap steps per 1,000, HURT − TODAY; Holm over the two (smaller p <=
0.025, larger <= 0.05): "the hurt sense helps Bob avoid harm" only if both pass; each also reported alone.
Secondaries: ADAPT − HURT on both rates; reflex-chosen share of bites; avoidance after the first bite; real meals per
1,000 and survival by arm; home-land survival HURT − TODAY (lower end of a 95% interval > −0.03).
  python analyse_v227.py   -> analysis.json, findings_numbers.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
T = HERE / "output" / "test"
SEEDS = range(1, 17)
ARMS = ("TODAY", "HURT", "ADAPT", "NOHARM")


def per(arm, key):
    out = []
    for s in SEEDS:
        d = json.loads((T / f"{arm}_{s}.json").read_text())
        lv = d["lives"]
        if key == "home":
            out.append(d["home_survival"])
        elif key == "reflex_share":
            b = sum(x["bites"] for x in lv)
            out.append(sum(x["reflex_bites"] for x in lv) / b if b else np.nan)
        elif key == "avoid_after":
            e = sum(x["enc_after"] for x in lv)
            out.append(sum(x["avoid_after"] for x in lv) / e if e else np.nan)
        else:
            out.append(float(np.mean([x[key] for x in lv])))
    return np.array(out, float)


def boot(d, lower_is_better=True):
    x = np.asarray(d, float)
    x = x[np.isfinite(x)]
    m = x[np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    p = float((m >= 0).mean()) if lower_is_better else float((m <= 0).mean())
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "p": p, "n": len(x),
            "minus": int((x < 0).sum()), "plus": int((x > 0).sum())}


def fmt(b):
    return f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['minus']}-/{b['plus']}+ of {b['n']}; p {b['p']:.4f})"


def main():
    bites = {a: per(a, "bites_per_1000") for a in ARMS}
    traps = {a: per(a, "trap_per_1000") for a in ARMS}
    pb, pt = boot(bites["HURT"] - bites["TODAY"]), boot(traps["HURT"] - traps["TODAY"])
    ps = sorted([pb["p"], pt["p"]])
    both = ps[0] <= 0.025 and ps[1] <= 0.05
    res = {"verdict": "THE HURT SENSE HELPS BOB AVOID HARM" if both else "NOT SHOWN (both)",
           "primary": {"poison bites per 1,000, HURT - TODAY": pb, "trap steps per 1,000, HURT - TODAY": pt},
           "each_alone": {"poison": pb["p"] <= 0.05, "trap": pt["p"] <= 0.05},
           "secondary": {"poison bites, ADAPT - HURT": boot(bites["ADAPT"] - bites["HURT"]),
                         "trap steps, ADAPT - HURT": boot(traps["ADAPT"] - traps["HURT"]),
                         "home survival, HURT - TODAY": boot(per("HURT", "home") - per("TODAY", "home"), False)},
           "means": {a: {k: float(np.nanmean(per(a, k))) for k in
                         ("bites_per_1000", "trap_per_1000", "meals_per_1000", "survived", "reflex_share",
                          "avoid_after", "home")} for a in ARMS}}
    h = res["secondary"]["home survival, HURT - TODAY"]
    res["no_loss_home"] = h["lo"] > -0.03
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-27 analysis (frozen script)", "", f"**VERDICT: {res['verdict']}**", ""]
    L += [f"- {k}: {fmt(v)}" for k, v in res["primary"].items()]
    L += [f"- each alone at one-sided 0.05: {res['each_alone']}", "", "## Secondaries"]
    L += [f"- {k}: {fmt(v)}" for k, v in res["secondary"].items()]
    L += [f"- no loss at home (lower end > -0.03): {res['no_loss_home']}", "", "## Means per arm", "",
          "| arm | bites /1000 | trap steps /1000 | meals /1000 | survival | reflex share of bites | avoided after 1st bite | home survival |",
          "|---|---|---|---|---|---|---|---|"]
    for a, m in res["means"].items():
        L.append(f"| {a} | {m['bites_per_1000']:.2f} | {m['trap_per_1000']:.2f} | {m['meals_per_1000']:.2f} | "
                 f"{m['survived']:.3f} | {m['reflex_share']:.3f} | {m['avoid_after']:.3f} | {m['home']:.3f} |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
