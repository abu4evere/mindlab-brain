"""V2-6's frozen analysis (questions.md, V26-frozen; amendment.md A1), written and committed before any main-run data.
Per seed the mean over its 50 lives; paired by seed; 95% percentile bootstrap over the 16 seeds, 10,000 resamples, a
fresh generator seeded V26_SEED = 20261201 for every interval. The decisions are read on CW2's test lands
(990001-050); the unseen lands (995001-050, V2-2's fresh deal) repeat every comparison beside them.
  Primary: flash meals per 1,000 steps, SIGNAL - NO-SIGNAL; a gain if the lower end > 0.
  "Bob learned to use the signal": the primary AND SIGNAL - SHAM AND SIGNAL - SIGNAL-OFF, each lower end > 0.
  "The test works": FOODMARK - NO-SIGNAL lower end > 0; if not, the study reads "inconclusive" whatever SIGNAL does.
  Inside the brain (exploratory): SIGNAL's planner value at the marked cell, signal on - off on the same states (and the
    critic's value at Bob's cell), per seed the mean over marked steps.
  Secondaries: the share of marked steps moving closer to the marked cell (SIGNAL vs SHAM) and to the flash (all arms);
    survival and lifespan; all meals per 1,000 steps; the snapshots at 250k and 500k (test lands); the training curves
    (flash meals per 1,000 training steps per 100k, from the training logs); flashes seen and eaten.
  python analyse_v26.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
SEEDS = list(range(1, 17))
V26_SEED = 20261201
TRAINED = ("SIGNAL", "SHAM", "NO-SIGNAL", "FOODMARK")
TESTS = TRAINED + ("SIGNAL-OFF",)
COPIES = ("250k", "500k", "end")


def lives(path):
    L = [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
    seen = {}
    for x in L:
        seen[x["land"]] = x                    # a resumed file keeps the last record of a land
    assert len(seen) == 50, (path, len(seen))
    return list(seen.values())


def path(lands, arm, s, copy="end"):
    return OUT / f"{lands}_{arm}_{s}{'' if copy == 'end' else '_' + copy}.jsonl"


def per_seed(lands, arm, key, copy="end"):
    return {s: float(np.mean([float(x[key]) for x in lives(path(lands, arm, s, copy))])) for s in SEEDS}


def pooled(lands, arm, num, den, copy="end"):
    """Per seed sum(num) / sum(den) over its lives (None if den is 0 for every life)."""
    out = {}
    for s in SEEDS:
        L = lives(path(lands, arm, s, copy))
        d = sum(float(x[den]) for x in L)
        out[s] = sum(float(x[num]) for x in L) / d if d > 0 else float("nan")
    return out


def diff(a, b):
    return {s: a[s] - b[s] for s in SEEDS}


def boot(d):
    x = np.array([d[s] for s in SEEDS])
    rng = np.random.default_rng(V26_SEED)
    idx = rng.integers(0, len(x), size=(10_000, len(x)))
    m = x[idx].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def fmt(b):
    return f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['pos']}+/{b['neg']}- of {b['n']})"


def mean_of(d):
    return float(np.mean([d[s] for s in SEEDS]))


def main():
    res, md = {}, ["# V2-6 analysis (frozen script analyse_v26.py)", ""]
    for lands in ("test", "unseen"):
        r = {}
        fm = {a: per_seed(lands, a, "flash_meals_per_1000") for a in TESTS}
        r["flash_meals_per_1000"] = {a: mean_of(fm[a]) for a in TESTS}
        r["primary"] = boot(diff(fm["SIGNAL"], fm["NO-SIGNAL"]))
        r["signal_vs_sham"] = boot(diff(fm["SIGNAL"], fm["SHAM"]))
        r["signal_vs_off"] = boot(diff(fm["SIGNAL"], fm["SIGNAL-OFF"]))
        r["foodmark_vs_nosignal"] = boot(diff(fm["FOODMARK"], fm["NO-SIGNAL"]))
        r["test_works"] = r["foodmark_vs_nosignal"]["lo"] > 0
        r["primary_gain"] = r["primary"]["lo"] > 0
        r["learned"] = r["primary_gain"] and r["signal_vs_sham"]["lo"] > 0 and r["signal_vs_off"]["lo"] > 0
        r["verdict"] = ("inconclusive (the positive control failed)" if not r["test_works"] else
                        "learned to use the signal" if r["learned"] else
                        "primary gain only (not all three)" if r["primary_gain"] else "not learned")
        # secondaries
        surv = {a: per_seed(lands, a, "survived") for a in TESTS}
        span = {a: per_seed(lands, a, "lifespan") for a in TESTS}
        meals = {a: per_seed(lands, a, "meals_per_1000") for a in TESTS}
        r["survival"] = {a: mean_of(surv[a]) for a in TESTS}
        r["lifespan"] = {a: mean_of(span[a]) for a in TESTS}
        r["meals_per_1000"] = {a: mean_of(meals[a]) for a in TESTS}
        r["survival_signal_vs_nosignal"] = boot(diff(surv["SIGNAL"], surv["NO-SIGNAL"]))
        r["survival_foodmark_vs_nosignal"] = boot(diff(surv["FOODMARK"], surv["NO-SIGNAL"]))
        r["lifespan_signal_vs_nosignal"] = boot(diff(span["SIGNAL"], span["NO-SIGNAL"]))
        r["meals_signal_vs_nosignal"] = boot(diff(meals["SIGNAL"], meals["NO-SIGNAL"]))
        tm = {a: pooled(lands, a, "toward_mark", "mark_steps") for a in ("SIGNAL", "SHAM")}
        r["toward_mark"] = {a: mean_of(tm[a]) for a in tm}
        r["toward_mark_signal_vs_sham"] = boot(diff(tm["SIGNAL"], tm["SHAM"]))
        tf = {a: pooled(lands, a, "toward_flash", "flash_steps") for a in TESTS}
        r["toward_flash"] = {a: mean_of(tf[a]) for a in TESTS}
        seen = {a: pooled(lands, a, "flash_seen", "flash_spawned") for a in TESTS}
        eaten = {a: pooled(lands, a, "flash_eaten", "flash_spawned") for a in TESTS}
        r["flash_seen_share"] = {a: mean_of(seen[a]) for a in TESTS}
        r["flash_eaten_share"] = {a: mean_of(eaten[a]) for a in TESTS}
        pq = pooled(lands, "SIGNAL", "probe_q_sum", "probe_n")
        pv = pooled(lands, "SIGNAL", "probe_v_sum", "probe_n")
        r["probe_planner_value_on_minus_off"] = boot(pq)
        r["probe_critic_value_on_minus_off"] = boot(pv)
        res[lands] = r
        tag = "CW2 test lands 990001-050 (the decisions)" if lands == "test" else "unseen lands 995001-050 (beside)"
        md += [f"## {tag}", "",
               "| arm | flash meals / 1,000 steps | survival | lifespan | all meals / 1,000 | flashes seen | eaten | toward flash |",
               "|---|---|---|---|---|---|---|---|"]
        for a in TESTS:
            md.append(f"| {a} | {r['flash_meals_per_1000'][a]:.3f} | {r['survival'][a]:.3f} | {r['lifespan'][a]:.0f} | "
                      f"{r['meals_per_1000'][a]:.2f} | {r['flash_seen_share'][a]:.3f} | {r['flash_eaten_share'][a]:.3f} | "
                      f"{r['toward_flash'][a]:.3f} |")
        md += ["",
               f"- **Primary** SIGNAL - NO-SIGNAL (flash meals / 1,000): {fmt(r['primary'])}",
               f"- SIGNAL - SHAM: {fmt(r['signal_vs_sham'])}",
               f"- SIGNAL - SIGNAL-OFF: {fmt(r['signal_vs_off'])}",
               f"- **Test works** FOODMARK - NO-SIGNAL: {fmt(r['foodmark_vs_nosignal'])}",
               f"- Verdict: **{r['verdict']}** (primary gain {r['primary_gain']}, learned {r['learned']}, test works {r['test_works']})",
               f"- Toward the marked cell: SIGNAL {r['toward_mark']['SIGNAL']:.3f}, SHAM {r['toward_mark']['SHAM']:.3f}; "
               f"difference {fmt(r['toward_mark_signal_vs_sham'])}",
               f"- Survival SIGNAL - NO-SIGNAL {fmt(r['survival_signal_vs_nosignal'])}; FOODMARK - NO-SIGNAL "
               f"{fmt(r['survival_foodmark_vs_nosignal'])}; lifespan SIGNAL - NO-SIGNAL {fmt(r['lifespan_signal_vs_nosignal'])}",
               f"- All meals / 1,000, SIGNAL - NO-SIGNAL: {fmt(r['meals_signal_vs_nosignal'])}",
               f"- Inside the brain (exploratory), SIGNAL, signal on - off: planner value at the marked cell "
               f"{fmt(r['probe_planner_value_on_minus_off'])}; critic value at Bob's cell {fmt(r['probe_critic_value_on_minus_off'])}",
               ""]
    # snapshots (test lands)
    snaps = {}
    md += ["## Snapshots (test lands; exploratory beside the 1M reading)", "",
           "| copy | SIGNAL - NO-SIGNAL | SIGNAL - SHAM | SIGNAL - SIGNAL-OFF | FOODMARK - NO-SIGNAL |", "|---|---|---|---|---|"]
    for c in COPIES:
        fm = {a: per_seed("test", a, "flash_meals_per_1000", c) for a in TESTS}
        snaps[c] = {"primary": boot(diff(fm["SIGNAL"], fm["NO-SIGNAL"])), "signal_vs_sham": boot(diff(fm["SIGNAL"], fm["SHAM"])),
                    "signal_vs_off": boot(diff(fm["SIGNAL"], fm["SIGNAL-OFF"])),
                    "foodmark_vs_nosignal": boot(diff(fm["FOODMARK"], fm["NO-SIGNAL"])),
                    "means": {a: mean_of(fm[a]) for a in TESTS}}
        md.append(f"| {c} | {fmt(snaps[c]['primary'])} | {fmt(snaps[c]['signal_vs_sham'])} | {fmt(snaps[c]['signal_vs_off'])} | "
                  f"{fmt(snaps[c]['foodmark_vs_nosignal'])} |")
    res["snapshots"] = snaps
    # training curves
    curves = {}
    for a in TRAINED:
        rows = {}
        for s in SEEDS:
            for row in json.loads((OUT / f"trainlog_{a}_{s}.json").read_text())["log"]:
                k = int(round(row["step"] / 100_000.0)) * 100
                rows.setdefault(k, []).append((row["flash_meals_per_1000"], row["Wg_norm"] + row["G_norm"], row["deaths_share"]))
        curves[a] = {k: {"flash_meals_per_1000": float(np.mean([v[0] for v in vs])),
                         "new_weight_norm": float(np.mean([v[1] for v in vs])),
                         "deaths_share": float(np.mean([v[2] for v in vs])), "n": len(vs)} for k, vs in sorted(rows.items())}
    res["training"] = curves
    md += ["", "## Training (flash meals per 1,000 training steps; new-weight norm), mean over seeds per 100k", "",
           "| k steps | " + " | ".join(TRAINED) + " |", "|---|" + "---|" * len(TRAINED)]
    for k in sorted(curves["SIGNAL"]):
        md.append(f"| {k} | " + " | ".join(
            f"{curves[a][k]['flash_meals_per_1000']:.2f} ({curves[a][k]['new_weight_norm']:.2f})" if k in curves[a] else "-"
            for a in TRAINED) + " |")
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))
    (OUT / "analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
