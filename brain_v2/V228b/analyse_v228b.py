"""V2-28b analysis (frozen before data; questions.md): V2-28's analysis, unchanged, on V2-28b's data, plus the
descriptive change from V2-28 (each arm's poison bites per 1,000, here minus the same arm and seed in V2-28).

Per seed (1-16), per arm-delay: the mean over its 50 test lives of each rate (per 1,000 living steps). Paired by seed;
percentile bootstrap (10,000, default_rng(0)); one-sided p = share of resampled means >= 0 ("fewer" contrasts).
PRIMARY: poison bites per 1,000, MEM − NOW, at D_short (S) and D_long (L); Holm over the two (smaller p <= 0.025, larger
<= 0.05). GUARD at each delay: safe-food bites per 1,000, MEM − NOW, 95% lower end > −0.20 x NOW's mean. A delay's YES
needs its primary (after Holm) and its guard.
Secondaries: MEM − SHUF poison bites at each delay; means per arm-delay (safe bites, meals, survival, sicknesses, final
hurt of the poison and the safe colour); home survival vs V2-27's HURT brains (lower end > −0.03); self-testing
(exploratory): pass-up rate after the first sickness while ambiguous, vs the both-safe copy.
  python analyse_v228b.py  -> analysis.json, findings_numbers.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
T = HERE / "output" / "test"
V227 = HERE.parent / "V227" / "output" / "test"
V228 = HERE.parent / "V228" / "output" / "test"
SEEDS = range(1, 17)
ARMS = [f"{k}-{d}" for d in ("S", "L") for k in ("NOW", "MEM", "SHUF")]
KEYS = ("poison_per_1000", "safe_per_1000", "meals_per_1000", "survived", "sick_per_1000", "hurt_poison", "hurt_safe")


def load(arm, s, base=None):
    return json.loads(((base or T) / f"{arm}_{s}.json").read_text())


def per(arm, key, base=None):
    out = []
    for s in SEEDS:
        d = load(arm, s, base)
        lv = d["lives"]
        if key == "home":
            out.append(d["home_survival"])
        elif key == "passup":
            o = sum(x["passup_opp"] for x in lv)
            out.append(sum(x["passup"] for x in lv) / o if o else np.nan)
        elif key == "passup_safe":
            out.append(d["safe_passup"] / d["safe_passup_opp"] if d["safe_passup_opp"] else np.nan)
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
    prim, guard, shuf = {}, {}, {}
    for d in ("S", "L"):
        now, mem, sh = (per(f"{k}-{d}", "poison_per_1000") for k in ("NOW", "MEM", "SHUF"))
        prim[d] = boot(mem - now)
        sn, sm = per(f"NOW-{d}", "safe_per_1000"), per(f"MEM-{d}", "safe_per_1000")
        g = boot(sm - sn, lower_is_better=False)
        g["margin"] = -0.20 * float(sn.mean())
        g["pass"] = g["lo"] > g["margin"]
        guard[d] = g
        shuf[d] = boot(mem - sh)
    order = sorted(prim, key=lambda k: prim[k]["p"])
    holm = {order[0]: prim[order[0]]["p"] <= 0.025, order[1]: prim[order[1]]["p"] <= 0.05 and prim[order[0]]["p"] <= 0.025}
    yes = {d: bool(holm[d] and guard[d]["pass"]) for d in ("S", "L")}
    h227 = np.array([json.loads((V227 / f"HURT_{s}.json").read_text())["home_survival"] for s in SEEDS])
    home = {a: boot(per(a, "home") - h227, lower_is_better=False) for a in ARMS}
    res = {"yes": yes, "holm": holm, "primary": {f"poison bites per 1,000, MEM - NOW, D_{d}": prim[d] for d in prim},
           "guard": {f"safe bites per 1,000, MEM - NOW, D_{d}": guard[d] for d in guard},
           "secondary": {f"poison bites per 1,000, MEM - SHUF, D_{d}": shuf[d] for d in shuf},
           "home_vs_V227_HURT": {a: {**home[a], "no_loss": home[a]["lo"] > -0.03} for a in ARMS},
           "means": {a: {**{k: float(np.nanmean(per(a, k))) for k in KEYS},
                         "home": float(np.mean(per(a, "home"))), "passup_after_sick": float(np.nanmean(per(a, "passup"))),
                         "passup_both_safe": float(np.nanmean(per(a, "passup_safe")))} for a in ARMS}}
    res["vs_V228_descriptive"] = {a: boot(per(a, "poison_per_1000") - per(a, "poison_per_1000", V228)) for a in ARMS}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-28b analysis (frozen script)", "", f"**YES at D_short: {yes['S']}; YES at D_long: {yes['L']}**", ""]
    L += [f"- {k}: {fmt(v)}" for k, v in res["primary"].items()]
    L += [f"- Holm: {holm}"]
    L += [f"- {k}: {fmt(v)}; margin {v['margin']:+.3f} -> {'ok' if v['pass'] else 'FAIL'}" for k, v in res["guard"].items()]
    L += ["", "## Secondaries"] + [f"- {k}: {fmt(v)}" for k, v in res["secondary"].items()]
    L += [f"- home survival {a} - V2-27 HURT: {fmt(v)} no loss {v['no_loss']}" for a, v in res["home_vs_V227_HURT"].items()]
    L += ["", "## Descriptive: poison bites per 1,000, V2-28b - V2-28, same arm and seed"]
    L += [f"- {a}: {fmt(v)}" for a, v in res["vs_V228_descriptive"].items()]
    L += ["", "## Means per arm-delay", "",
          "| arm | poison /1000 | safe /1000 | meals /1000 | survival | sick /1000 | hurt(poison) | hurt(safe) | home | pass-up after sick | pass-up both-safe |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for a, m in res["means"].items():
        L.append(f"| {a} | {m['poison_per_1000']:.2f} | {m['safe_per_1000']:.2f} | {m['meals_per_1000']:.2f} | "
                 f"{m['survived']:.3f} | {m['sick_per_1000']:.2f} | {m['hurt_poison']:.3f} | {m['hurt_safe']:.3f} | "
                 f"{m['home']:.3f} | {m['passup_after_sick']:.3f} | {m['passup_both_safe']:.3f} |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
