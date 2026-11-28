"""V2-4's frozen analysis (questions.md, Measures), written and committed before any main-run test life.
Per seed: the mean over its 50 lives; paired by seed; percentile bootstrap over the 16 seeds, 10,000 resamples, a fresh
generator seeded V24_SEED = 20261202 for every interval. FROZEN = the RMS walker unchanged. FROZEN, FREE and SLOW are
V2-3's files (V23/output, V23/bp_output), reused.
  Primary, conclusion 1 ("keeps learning without losing", the study's YES), per arm SLEEP and SLEEP-TAG, with 97.5%
    intervals (Bonferroni for two arms), all needed:
      B survival (test lands 997001-050) arm - FROZEN lower end > 0;
      B survival arm - FREE lower end > -0.03;
      the Bob Profile vs RMS, no test's lower end below -0.05 (each test's main 0-1 score as V2-2/V2-3: the first of
        success, survived, ratio, tracks, else lifespan / 3000);
      home survival (910001-050) arm - FROZEN lower end > -0.03.
    YES if either arm passes.
  Conclusion 2 ("protects without blocking"; descriptive, never called lifelong learning), per arm, the same 97.5%
    intervals: the no-loss part (Bob Profile and home as above) AND B survival arm - FREE lower end > -0.03 AND B survival
    arm - FROZEN mean > 0.
  Do the tags matter (key secondary, 95%): SLEEP-TAG - SLEEP and SLEEP-TAG - SHAM-TAG on the Bob Profile mean and on home
    survival; "the tags matter" only if both lower ends on the Bob Profile mean are above 0.
  Secondaries (never the primary; 95%): SHAM-TAG's conclusion 1 and 2 parts; policy retention KL(pi_old || pi_now) on
    2,000 independent home states (every arm incl. FREE and SLOW, and the snapshots); V2-3's dominance rule against SLOW
    for each new arm; B and home survival at the 250k and 500k snapshots (arm - FROZEN); weight drift; R2 and A5s alone
    (arm - RMS); NOISE20 / NOISE76 beside SLOW and FREE (Bob Profile tests vs RMS, home vs FROZEN); the notebook audits;
    the consolidation logs; updates and compute against FREE and SLOW.
  python analyse_v24.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT, BP = HERE / "output", HERE / "bp_output"
V23_OUT, V23_BP = HERE.parent / "V23" / "output", HERE.parent / "V23" / "bp_output"
SEEDS = list(range(1, 17))
V24_SEED = 20261202
NEW = ("SLEEP", "SLEEP-TAG", "SHAM-TAG")
PRIMARY = ("SLEEP", "SLEEP-TAG")
REUSED = ("FREE", "SLOW")
NOISES = ("NOISE20", "NOISE76")
BP_TESTS = ("L2", "R2", "R5d", "M2", "M2e", "G2", "A2", "A5s")


def out_dir(arm):
    return V23_OUT if arm in ("FROZEN",) + REUSED else OUT


def bp_dir(who):
    return V23_BP if who in ("RMS",) + REUSED else BP


def lives(arm, name):
    L = [json.loads(x) for x in (out_dir(arm) / name).read_text().splitlines() if x.strip()]
    assert len(L) == 50 and len({x["land"] for x in L}) == 50, (name, len(L))
    return L


def boot(d, level=95.0, seeds=SEEDS):
    d = np.array([d[s] for s in seeds], float)
    idx = np.random.default_rng(V24_SEED).integers(0, len(d), (10_000, len(d)))
    m = d[idx].mean(1)
    a = (100.0 - level) / 2
    return {"mean": float(d.mean()), "lo": float(np.percentile(m, a)), "hi": float(np.percentile(m, 100 - a)),
            "level": level, "n": int(len(d)), "pos": int((d > 0).sum()), "neg": int((d < 0).sum())}


def per_seed(kind, arm, key, tag=""):
    t = "" if arm == "FROZEN" else tag
    return {s: float(np.mean([float(x[key]) for x in lives(arm, f"{kind}_{arm}_{s}{t}.jsonl")])) for s in SEEDS}


def diff(a, b):
    return {s: a[s] - b[s] for s in SEEDS}


def bp_score(who):
    res = {}
    for t in BP_TESTS:
        vals = {}
        for s in SEEDS:
            d = json.loads((bp_dir(who) / f"{t}_{who}_{s}.json").read_text())
            key = next((k for k in ("success", "survived", "ratio", "tracks") if k in d), None)
            vals[s] = float(d[key]) if key else float(d["lifespan"]) / 3000.0
        res[t] = vals
    return res


def bp_mean(sc):
    return {s: float(np.mean([sc[t][s] for t in BP_TESTS])) for s in SEEDS}


def main():
    arms = ("FROZEN",) + REUSED + NEW
    bs = {a: per_seed("B", a, "survived") for a in arms}
    bl = {a: per_seed("B", a, "lifespan") for a in arms}
    hs = {a: per_seed("H", a, "survived") for a in arms + NOISES}
    bpr = {w: bp_score(w) for w in ("RMS",) + REUSED + NEW + NOISES}
    bpm = {w: bp_mean(bpr[w]) for w in bpr}
    res = {"means": {a: {"B_survival": float(np.mean(list(bs[a].values()))) if a in bs else None,
                         "B_lifespan": float(np.mean(list(bl[a].values()))) if a in bl else None,
                         "home_survival": float(np.mean(list(hs[a].values()))),
                         "bob_profile_mean": float(np.mean(list(bpm["RMS" if a == "FROZEN" else a].values())))}
                     for a in arms + NOISES}}

    def conclusions(a, level):
        gF = boot(diff(bs[a], bs["FROZEN"]), level)
        gR = boot(diff(bs[a], bs["FREE"]), level)
        tests = {t: boot(diff(bpr[a][t], bpr["RMS"][t]), level) for t in BP_TESTS}
        worse = [t for t, b in tests.items() if b["lo"] < -0.05]
        home = boot(diff(hs[a], hs["FROZEN"]), level)
        no_loss = (not worse) and home["lo"] > -0.03
        c1 = gF["lo"] > 0 and gR["lo"] > -0.03 and no_loss
        c2 = no_loss and gR["lo"] > -0.03 and gF["mean"] > 0
        return {"B_minus_FROZEN": gF, "B_minus_FREE": gR, "bob_profile_vs_RMS": tests, "worse_beyond_margin": worse,
                "home_minus_FROZEN": home, "no_loss": bool(no_loss), "conclusion1": bool(c1), "conclusion2": bool(c2)}
    res["primary"] = {a: conclusions(a, 97.5) for a in PRIMARY}
    res["answer_yes"] = any(res["primary"][a]["conclusion1"] for a in PRIMARY)
    res["conclusion2_any"] = any(res["primary"][a]["conclusion2"] for a in PRIMARY)
    res["sham_secondary"] = conclusions("SHAM-TAG", 95.0)
    res["primary_parts_at_95"] = {a: conclusions(a, 95.0) for a in PRIMARY}

    tm = {}
    for b in ("SLEEP", "SHAM-TAG"):
        tm[b] = {"bob_profile_mean": boot(diff(bpm["SLEEP-TAG"], bpm[b])), "home_survival": boot(diff(hs["SLEEP-TAG"], hs[b])),
                 "B_survival": boot(diff(bs["SLEEP-TAG"], bs[b]))}
    res["tags_matter"] = tm
    res["tags_matter_yes"] = bool(tm["SLEEP"]["bob_profile_mean"]["lo"] > 0 and tm["SHAM-TAG"]["bob_profile_mean"]["lo"] > 0)

    vs_free, vs_slow = {}, {}
    for p in NEW:
        vs_free[p] = {"B_survival": boot(diff(bs[p], bs["FREE"])), "home_survival": boot(diff(hs[p], hs["FREE"])),
                      "bob_profile_mean": boot(diff(bpm[p], bpm["FREE"]))}
        bB = boot(diff(bs[p], bs["SLOW"]))
        rh, rp = boot(diff(hs[p], hs["SLOW"])), boot(diff(bpm[p], bpm["SLOW"]))
        dom = ((bB["lo"] > 0 and rh["lo"] > -0.03 and rp["lo"] > -0.03) or
               ((rh["lo"] > 0 or rp["lo"] > 0) and bB["lo"] > -0.03))
        vs_slow[p] = {"B_survival": bB, "home_survival": rh, "bob_profile_mean": rp, "beats_slow": bool(dom)}
    res["vs_free"], res["vs_slow"] = vs_free, vs_slow
    res["B_lifespan_minus_FROZEN"] = {a: boot(diff(bl[a], bl["FROZEN"])) for a in REUSED + NEW}
    res["R2_A5s_vs_RMS"] = {a: {t: boot(diff(bpr[a][t], bpr["RMS"][t])) for t in ("R2", "A5s")}
                            for a in REUSED + NEW + NOISES}
    res["noise"] = {a: {"bob_profile_vs_RMS": {t: boot(diff(bpr[a][t], bpr["RMS"][t])) for t in BP_TESTS},
                        "bob_profile_mean_vs_RMS": boot(diff(bpm[a], bpm["RMS"])),
                        "home_minus_FROZEN": boot(diff(hs[a], hs["FROZEN"]))} for a in NOISES}
    res["noise"]["NOISE20_costs_R2_or_A5s"] = bool(min(res["noise"]["NOISE20"]["bob_profile_vs_RMS"][t]["lo"]
                                                       for t in ("R2", "A5s")) < -0.05)

    snaps = {}
    for k in ("snap250k", "snap500k"):
        snaps[k] = {}
        for a in REUSED + NEW:
            try:
                sb, sh = per_seed("B", a, "survived", "_" + k), per_seed("H", a, "survived", "_" + k)
            except (FileNotFoundError, AssertionError) as e:
                snaps[k][a] = {"missing": str(e)}
                continue
            snaps[k][a] = {"B_minus_FROZEN": boot(diff(sb, bs["FROZEN"])), "home_minus_FROZEN": boot(diff(sh, hs["FROZEN"]))}
    res["snapshots"] = snaps

    ret = {}
    for s in SEEDS:
        p = OUT / f"retention_{s}.json"
        if p.exists():
            ret[s] = json.loads(p.read_text())
    keys = sorted({k for r in ret.values() for k, v in r.items() if isinstance(v, float)})
    res["retention_kl"] = {k: {"mean": float(np.mean([ret[s][k] for s in ret if ret[s].get(k) is not None])),
                               "seeds": sum(ret[s].get(k) is not None for s in ret)} for k in keys}
    if len(ret) == 16:
        res["retention_kl_vs_FREE"] = {a: boot({s: ret[s][a] - ret[s]["FREE"] for s in SEEDS}) for a in ("SLOW",) + NEW}

    drift, comp, cons, aud = {}, {}, {}, {}
    for a in REUSED + NEW:
        rows = [json.loads((out_dir(a) / f"trainlog_{a}_{s}.json").read_text()) for s in SEEDS]
        last = [r["log"][-1] for r in rows]
        drift[a] = float(np.mean([r["drift"] for r in last]))
        comp[a] = {"seconds_mean": float(np.mean([r["seconds"] for r in last]))}
        if a in NEW:
            comp[a].update(updates_B=float(np.mean([r["updates"] for r in last])),
                           consolidation_paid=float(np.mean([r["paid"] for r in last])),
                           owed_at_end=float(np.mean([r["owed"] for r in last])),
                           payments=float(np.mean([r["payments"] for r in last])))
            logs = [json.loads((OUT / f"sleeplog_{a}_{s}.json").read_text()) for s in SEEDS]
            allp = [p for lg in logs for p in lg]
            cons[a] = {"payments": len(allp), "at_sleep": sum(p["where"] == "sleep" for p in allp),
                       "at_end": sum(p["where"] == "end" for p in allp),
                       "capped": sum(p["paid"] == 64 and p["owed"] > 64 for p in allp),
                       "max_owed": max(p["owed"] for p in allp), "gnorm_mean": float(np.mean([p["gnorm"] for p in allp])),
                       "kl_mean": float(np.mean([p["kl"] for p in allp])),
                       "kl_last_10pct": float(np.mean([p["kl"] for lg in logs for p in lg[int(0.9 * len(lg)):]]))}
            aud[a] = [r["audit"] for r in rows]
    res["drift_at_1M"], res["compute"], res["consolidation"] = drift, comp, cons
    au = aud.get("SLEEP") or next(iter(aud.values()))
    res["notebook_audit"] = {"per_seed": au, "hard_share_min": min(x["hard_share"] for x in au),
                             "r2_like_share_mean": float(np.mean([x["r2_like_share"] for x in au])),
                             "ess_fraction_mean": float(np.mean([x["ess_fraction"] for x in au])),
                             "top10_surprise_mean": {k: float(np.mean([x["top10_surprise"][k] for x in au]))
                                                     for k in au[0]["top10_surprise"]},
                             "top10_danger_mean": {k: float(np.mean([x["top10_danger"][k] for x in au]))
                                                   for k in au[0]["top10_danger"]},
                             "same_for_every_arm": all(aud[a] == au for a in aud)}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    f = lambda b: (f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['pos']}+/{b['neg']}- of {b['n']}"
                   f"{'' if b['level'] == 95.0 else ', ' + str(b['level']) + '%'})")
    L = ["# V2-4 analysis (frozen script)", "",
         f"**Answer, conclusion 1 (SLEEP or SLEEP-TAG keeps learning without losing, 97.5%): "
         f"{'YES' if res['answer_yes'] else 'NO'}**", "",
         f"Conclusion 2 (protects without blocking, descriptive): {'yes' if res['conclusion2_any'] else 'no'}. "
         f"The tags matter: {'yes' if res['tags_matter_yes'] else 'no'}.", "",
         "| arm | B survival | B lifespan | home survival | Bob Profile mean |", "|---|---|---|---|---|"]
    for a, v in res["means"].items():
        bsv = "—" if v["B_survival"] is None else f"{v['B_survival']:.3f}"
        blv = "—" if v["B_lifespan"] is None else f"{v['B_lifespan']:.0f}"
        L.append(f"| {a} | {bsv} | {blv} | {v['home_survival']:.3f} | {v['bob_profile_mean']:.3f} |")
    L += ["", "## Primary (97.5%)"]
    for a, p in res["primary"].items():
        lo = ", ".join(f"{t} {b['lo']:+.3f}" for t, b in p["bob_profile_vs_RMS"].items())
        L += [f"- **{a}: conclusion 1 {p['conclusion1']}, conclusion 2 {p['conclusion2']}** — B − FROZEN "
              f"{f(p['B_minus_FROZEN'])}; B − FREE {f(p['B_minus_FREE'])}; home − FROZEN {f(p['home_minus_FROZEN'])}; "
              f"Bob Profile worse beyond margin {p['worse_beyond_margin']} (lower ends: {lo})"]
    p = res["sham_secondary"]
    L += [f"- SHAM-TAG (secondary, 95%): conclusion 1 parts {p['conclusion1']}, 2 {p['conclusion2']} — B − FROZEN "
          f"{f(p['B_minus_FROZEN'])}; B − FREE {f(p['B_minus_FREE'])}; home {f(p['home_minus_FROZEN'])}; worse "
          f"{p['worse_beyond_margin']}"]
    L += ["", "## Do the tags matter (95%)"]
    L += [f"- SLEEP-TAG − {b}: Bob Profile mean {f(v['bob_profile_mean'])}; home {f(v['home_survival'])}; "
          f"B {f(v['B_survival'])}" for b, v in tm.items()]
    L += ["", "## Against SLOW (V2-3's dominance rule) and FREE"]
    L += [f"- {p}: beats SLOW {v['beats_slow']} — B {f(v['B_survival'])}; home {f(v['home_survival'])}; "
          f"Bob Profile mean {f(v['bob_profile_mean'])}" for p, v in vs_slow.items()]
    L += [f"- {p} − FREE: B {f(v['B_survival'])}; home {f(v['home_survival'])}; Bob Profile mean "
          f"{f(v['bob_profile_mean'])}" for p, v in vs_free.items()]
    L += ["", "## Secondaries", "R2 and A5s, arm − RMS:"]
    L += [f"- {a}: R2 {f(v['R2'])}; A5s {f(v['A5s'])}" for a, v in res["R2_A5s_vs_RMS"].items()]
    L += [f"NOISE: NOISE20 costs R2 or A5s beyond −0.05: {res['noise']['NOISE20_costs_R2_or_A5s']}"]
    L += [f"- {a}: Bob Profile mean − RMS {f(res['noise'][a]['bob_profile_mean_vs_RMS'])}; home − FROZEN "
          f"{f(res['noise'][a]['home_minus_FROZEN'])}; worse beyond margin "
          f"{[t for t, b in res['noise'][a]['bob_profile_vs_RMS'].items() if b['lo'] < -0.05]}" for a in NOISES]
    L += ["B lifespan, arm − FROZEN:"] + [f"- {a}: {f(b)}" for a, b in res["B_lifespan_minus_FROZEN"].items()]
    for k, d in snaps.items():
        L += [f"Snapshot {k}:"] + [f"- {a}: " + (v["missing"] if "missing" in v else
                                   f"B {f(v['B_minus_FROZEN'])}; home {f(v['home_minus_FROZEN'])}") for a, v in d.items()]
    L += ["Retention KL(pi_old || pi_now) on 2,000 independent home states (mean over seeds): " +
          ", ".join(f"{k} {v['mean']:.4f}" for k, v in res["retention_kl"].items())]
    if "retention_kl_vs_FREE" in res:
        L += [f"- {a} − FREE: {f(b)}" for a, b in res["retention_kl_vs_FREE"].items()]
    L += ["Weight drift from RMS at 1M: " + ", ".join(f"{a} {v:.3f}" for a, v in drift.items())]
    L += ["Compute: " + "; ".join(f"{a} " + ", ".join(f"{k} {v:.0f}" for k, v in c.items()) for a, c in comp.items())]
    L += ["Consolidation: " + "; ".join(f"{a} " + ", ".join(f"{k} {v:.4g}" for k, v in c.items()) for a, c in cons.items())]
    na = res["notebook_audit"]
    L += [f"Notebook: hard share min {na['hard_share_min']:.3f}; R2-like share mean {na['r2_like_share_mean']:.3f}; "
          f"effective sample fraction (tagged) {na['ess_fraction_mean']:.3f}; top-10% surprise make-up "
          f"{ {k: round(v, 3) for k, v in na['top10_surprise_mean'].items()} }; danger footnote "
          f"{ {k: round(v, 3) for k, v in na['top10_danger_mean'].items()} }; same notebook for every arm "
          f"{na['same_for_every_arm']}"]
    (OUT / "analysis.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
