"""V2-24's frozen analysis (questions.md, V224-frozen; amendment A1), committed before any data.
  python analyse_v224.py  -> output/analysis.json, output/analysis.md
Per seed the 50 test lives are pooled as V2-17's analysis does (onset energy over winters reached alive; the season
signature from the pooled meal counts). Paired by seed; percentile bootstrap over seeds (10,000, numpy seed 0).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
OUT = HERE / "output"
T = OUT / "test"
BOB = MIND / "brain_v2" / "V223" / "output" / "test"
SEEDS = range(1, 17)
GAMMAS = ("0.97", "0.995")


def lives(path):
    if not path.exists():
        return None
    seen = {}
    for x in path.read_text().splitlines():
        if x.strip():
            r = json.loads(x)
            seen[r["land"]] = r
    return list(seen.values()) or None


def onset(lv):
    e = [x for r in lv for x in r["onsetE"]]
    return float(np.mean(e)) if e else float("nan")


def signature(lv):                                   # V2-17's analyse_v217.signature
    i = np.sum([r["meals_in"] for r in lv], 0)
    o = np.sum([r["meals_out"] for r in lv], 0)
    return float(i[0] / i[1] if i[1] else 0.0) - float(o[0] / o[1] if o[1] else 0.0)


def past(lv):
    return float(np.mean([r["past_last_winter"] for r in lv]))


def autend(lv):
    e = [x for r in lv for x in r["aut_endE"]]
    return float(np.mean(e)) if e else float("nan")


def per(cond, brain, fn, folder=T):
    out = {}
    for s in SEEDS:
        lv = lives(folder / f"{cond}_{brain}_{s}.jsonl")
        out[s] = fn(lv) if lv else None
    return out


def diff(a, b):
    return {s: None if a.get(s) is None or b.get(s) is None else a[s] - b[s] for s in SEEDS}


def boot(d):
    x = np.array([v for v in d.values() if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return None
    rng = np.random.default_rng(0)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x)),
            "p_le0": float((m <= 0).mean()), "plus": int((x > 0).sum()), "minus": int((x < 0).sum())}


def final_budget(arm, seed):
    """The last snapshot an arm reached (its extended budget), from the files present."""
    ms = sorted(int(p.stem.split("_")[-1][:-1]) for p in OUT.glob(f"{arm}_{seed}_*M.pt"))
    return f"{ms[-1]}M" if ms else None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"primary": {}, "secondary": {}, "home": {}}
    ps = {}
    for g in GAMMAS:
        fill = boot(diff(per("W", f"GRU-{g}-W@1M", onset), per("W", f"GRU-HOME-{g}", onset)))
        sig = boot(diff(per("W", f"GRU-{g}-W@1M", signature), per("U", f"GRU-{g}-U@1M", signature)))
        ps[g] = max(fill["p_le0"], sig["p_le0"]) if fill and sig else 1.0
        res["primary"][g] = {"fill_up": fill, "signature": sig, "p": ps[g]}
    order = sorted(GAMMAS, key=lambda g: ps[g])                 # Holm, one-sided alpha 0.025
    holm_ok = {}
    for k, g in enumerate(order):
        holm_ok[g] = ps[g] <= 0.025 / (len(order) - k) and (k == 0 or holm_ok[order[k - 1]])
    for g in GAMMAS:
        f = res["primary"][g]["fill_up"]
        res["primary"][g]["prepares"] = bool(holm_ok[g] and f and f["mean"] >= 10.0)
        res["primary"][g]["fill_excludes_10"] = bool(f and f["hi"] < 10.0)
    any_prep = any(res["primary"][g]["prepares"] for g in GAMMAS)
    all_excl = all(res["primary"][g]["fill_excludes_10"] for g in GAMMAS)
    res["verdict"] = ("A STANDARD CONFIGURATION PREPARES" if any_prep else
                      "STANDARD AGENTS FAIL" if all_excl else "INCONCLUSIVE")
    # secondaries
    sec = res["secondary"]
    bob_on, bob_past = per("W", "ONE", onset, BOB), per("W", "ONE", past, BOB)
    for g in GAMMAS:
        sec[f"Bob - GRU-{g}-W onset"] = boot(diff(bob_on, per("W", f"GRU-{g}-W@1M", onset)))
        sec[f"Bob - GRU-{g}-W past last winter"] = boot(diff(bob_past, per("W", f"GRU-{g}-W@1M", past)))
        ao = diff(per("AO", f"GRU-{g}-W@1M", autend), per("AO", f"GRU-HOME-{g}", autend))
        wo = diff(per("WO", f"GRU-{g}-W@1M", onset), per("WO", f"GRU-HOME-{g}", onset))
        sec[f"GRU-{g}-W probes AO gain"] = boot(ao)
        sec[f"GRU-{g}-W probes WO gain"] = boot(wo)
        sec[f"GRU-{g}-W anticipation (AO gain - WO gain)"] = boot(diff(ao, wo))
        sec[f"GRU-{g}-W past last winter - GRU-HOME"] = boot(diff(per("W", f"GRU-{g}-W@1M", past),
                                                                 per("W", f"GRU-HOME-{g}", past)))
    mem_on = per("W", "GRU-MEM-HURTS@1M", onset)
    sec["GRU-MEM-HURTS - GRU-0.97-W onset"] = boot(diff(mem_on, per("W", "GRU-0.97-W@1M", onset)))
    sec["GRU-MEM-HURTS - GRU-0.97-W past last winter"] = boot(diff(per("W", "GRU-MEM-HURTS@1M", past),
                                                                   per("W", "GRU-0.97-W@1M", past)))
    sec["GRU-MEM-HURTS fill-up vs GRU-HOME-0.97"] = boot(diff(mem_on, per("W", "GRU-HOME-0.97", onset)))
    sec["Bob - GRU-MEM-HURTS onset"] = boot(diff(bob_on, mem_on))
    # extended budgets (descriptive): each seed's final snapshot
    ext = {}
    for g in GAMMAS:
        w = {s: None for s in SEEDS}
        for s in SEEDS:
            fb = final_budget(f"GRU-{g}-W", s)
            lv = lives(T / f"W_GRU-{g}-W@{fb}_{s}.jsonl") if fb else None
            w[s] = onset(lv) if lv else None
        ext[f"GRU-{g}-W final-budget fill-up"] = boot(diff(w, per("W", f"GRU-HOME-{g}", onset)))
    res["extended"] = ext
    # PPO-LSTM (secondary, exploratory, seeds 1-8; added with amendment A2, before any PPO data)
    def per8(cond, brain, fn):
        return {k: v for k, v in per(cond, brain, fn).items() if k <= 8}
    ppo = {"fill-up PPO-LSTM-W@1M - PPO-HOME (W onset)": boot(diff(per8("W", "PPO-LSTM-W@1M", onset), per8("W", "PPO-HOME", onset))),
           "past last winter PPO-LSTM-W@1M - PPO-HOME": boot(diff(per8("W", "PPO-LSTM-W@1M", past), per8("W", "PPO-HOME", past))),
           "Bob - PPO-LSTM-W@1M onset (seeds 1-8)": boot(diff({k: v for k, v in bob_on.items() if k <= 8},
                                                                per8("W", "PPO-LSTM-W@1M", onset)))}
    res["ppo"] = ppo
    # home phase
    import torch
    for g in GAMMAS:
        rows = []
        for s in SEEDS:
            p = OUT / f"home_{g}_{s}.pt"
            if p.exists():
                ck = torch.load(p, weights_only=False)
                rows.append(ck["log"][-1] | {"seed": s, "reached": ck["reached"]})
        res["home"][g] = {"n": len(rows), "reached": sum(r["reached"] for r in rows),
                          "steps_mean": float(np.mean([r["steps"] for r in rows])) if rows else None,
                          "survival_mean": float(np.mean([r["home_survival"] for r in rows])) if rows else None,
                          "meanE_mean": float(np.mean([r["meanE"] for r in rows])) if rows else None}
    res["means"] = {b: {"W onset": float(np.nanmean([v for v in per("W", b, onset).values() if v is not None] or [np.nan])),
                        "W past": float(np.nanmean([v for v in per("W", b, past).values() if v is not None] or [np.nan]))}
                    for b in ("GRU-HOME-0.97", "GRU-HOME-0.995", "GRU-0.97-W@1M", "GRU-0.995-W@1M", "GRU-MEM-HURTS@1M")}
    res["means"]["Bob (V2-23 ONE)"] = {"W onset": float(np.mean([v for v in bob_on.values() if v is not None])),
                                       "W past": float(np.mean([v for v in bob_past.values() if v is not None]))}
    OUT.mkdir(exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    def f(d):
        if not d:
            return "n/a"
        return f"{d['mean']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] ({d['plus']}+/{d['minus']}- of {d['n']}; p {d['p_le0']:.4f})"
    L = ["# V2-24 analysis (frozen script)", "", f"**VERDICT: {res['verdict']}**", ""]
    for g in GAMMAS:
        r = res["primary"][g]
        L.append(f"- gamma {g}: fill-up (GRU-W - GRU-HOME, W onset) {f(r['fill_up'])}; signature (W - U) "
                 f"{f(r['signature'])}; p {r['p']:.4f}; prepares {r['prepares']}; fill-up excludes +10 {r['fill_excludes_10']}")
    L += ["", "## Secondaries"] + [f"- {k}: {f(v)}" for k, v in sec.items()]
    L += ["", "## Extended budgets (descriptive)"] + [f"- {k}: {f(v)}" for k, v in ext.items()]
    L += ["", "## PPO-LSTM (secondary, 8 seeds)"] + [f"- {k}: {f(v)}" for k, v in ppo.items()]
    L += ["", "## Home phase"] + [f"- gamma {g}: {json.dumps(v)}" for g, v in res["home"].items()]
    L += ["", "## Means"] + [f"- {k}: {json.dumps({kk: round(vv, 3) for kk, vv in v.items()})}" for k, v in res["means"].items()]
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
