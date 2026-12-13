"""Blind recompute of Mind Lab V2-17 from raw files only (written without seeing analyse_v217.py).

Reads D:/mindlab/brain_v2/{V215,V216,V217}/output; writes nothing inside D:/mindlab.
Per seed: mean over its 50 test lives (energy pooled over all winters/autumns of the seed's lives;
signature pooled over the seed's meal counts; h by phase averaged over lives that have the phase).
Paired by seed 1-16; 95% percentile bootstrap over seeds, 10,000 resamples.
"""
import json
import os
import sys

import numpy as np

ROOT = "D:/mindlab/brain_v2"
SEEDS = list(range(1, 17))
NBOOT = 10000
RNG = np.random.default_rng(917_2026_1212)
BOOT_IDX = RNG.integers(0, len(SEEDS), size=(NBOOT, len(SEEDS)))

ARM_DIR = {"FROZEN": "V215", "FREE": "V215", "ANTIC": "V216", "ANTIC-U": "V216",
           "ANTIC2": "V217", "ANTIC2R": "V217", "ANTIC2-U": "V217", "ANTIC2R-U": "V217"}

counts_log = []


def load_lives(world, arm, seed, tag=""):
    path = f"{ROOT}/{ARM_DIR[arm]}/output/test/{world}_{arm}_{seed}{tag}.jsonl"
    by_land = {}
    nlines = 0
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            nlines += 1
            d = json.loads(line)
            by_land[d["land"]] = d  # keep the last if a land repeats
    lives = list(by_land.values())
    counts_log.append((world, arm, seed, tag, nlines, len(lives)))
    return lives


def died_outside_rule(d):
    if d["survived"] >= 0.5:
        return False
    life = d["lifespan"]
    L = d["L"]
    inside = any(w0 <= life < w0 + L for w0 in d["wins"])
    return not inside


def seed_stats(lives):
    onset = [e for d in lives for e in d["onsetE"]]
    aut = [e for d in lives for e in d["aut_endE"]]
    in_a = sum(d["meals_in"][0] for d in lives)
    in_n = sum(d["meals_in"][1] for d in lives)
    out_a = sum(d["meals_out"][0] for d in lives)
    out_n = sum(d["meals_out"][1] for d in lives)
    s_in = in_a / in_n if in_n > 0 else np.nan
    s_out = out_a / out_n if out_n > 0 else np.nan
    st = {
        "n": len(lives),
        "onsetE": float(np.mean(onset)) if onset else np.nan,
        "autE": float(np.mean(aut)) if aut else np.nan,
        "plw": float(np.mean([d["past_last_winter"] for d in lives])),
        "sig": s_in - s_out,
        "dow_rule": float(np.mean([died_outside_rule(d) for d in lives])),
    }
    if all("died_outside_winter" in d for d in lives):
        st["dow_field"] = float(np.mean([bool(d["died_outside_winter"]) for d in lives]))
        st["dow_mismatch"] = int(sum(bool(d["died_outside_winter"]) != died_outside_rule(d) for d in lives))
    if all("h_by_phase" in d for d in lives):
        for ph in ("late", "early", "calm", "winter", "other"):
            vals = [d["h_by_phase"][ph] for d in lives if ph in d["h_by_phase"]]
            st["h_" + ph] = float(np.mean(vals)) if vals else np.nan
    return st


_cache = {}


def S(world, arm, tag=""):
    key = (world, arm, tag)
    if key not in _cache:
        _cache[key] = {s: seed_stats(load_lives(world, arm, s, tag)) for s in SEEDS}
    return _cache[key]


def vec(world, arm, field, tag=""):
    st = S(world, arm, tag)
    return np.array([st[s].get(field, np.nan) for s in SEEDS], dtype=float)


def rmw(arm):
    out = {}
    for s in SEEDS:
        path = f"{ROOT}/{ARM_DIR[arm]}/output/tests/RMW_{arm}_{s}.json"
        with open(path, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        bare = d["tests"]["BARE"]
        home = np.mean([x["survived"] for x in bare["body"]])
        a5s = np.mean([x["survived"] for x in bare["planner"]])
        r2 = np.mean([bool(b) for b in d["tests"]["R2"]["planner"]["disturbed"]])
        out[s] = {"home": home, "A5s": a5s, "R2": r2,
                  "n_home": len(bare["body"]), "n_a5s": len(bare["planner"]),
                  "n_r2": len(d["tests"]["R2"]["planner"]["disturbed"])}
    return out


def memw(arm):
    w4, w9 = [], []
    for s in SEEDS:
        d = np.load(f"{ROOT}/V217/output/net_{arm}_{s}.npz")
        w = d["mem_w"]
        w4.append(float(w[4]))
        w9.append(float(w[9]))
    return np.array(w4), np.array(w9)


def summ(diff):
    """mean, 95% percentile bootstrap over seeds, + and - seed counts, n seeds used."""
    diff = np.asarray(diff, dtype=float)
    ok = ~np.isnan(diff)
    if ok.all():
        boots = diff[BOOT_IDX].mean(axis=1)
    else:
        dd = diff[ok]
        idx = RNG.integers(0, len(dd), size=(NBOOT, len(dd)))
        boots = dd[idx].mean(axis=1)
    d = diff[ok]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"mean": float(d.mean()), "lo": float(lo), "hi": float(hi),
            "plus": int((d > 0).sum()), "minus": int((d < 0).sum()), "n": int(ok.sum())}


def fmt(r, nd=2):
    return (f"{r['mean']:+.{nd}f} [{r['lo']:+.{nd}f}, {r['hi']:+.{nd}f}]  "
            f"+{r['plus']}/-{r['minus']} (n={r['n']})")


def main():
    res = {}
    lines = []

    def rep(label, r, nd=2):
        res[label] = r
        lines.append(f"{label:<62s} {fmt(r, nd)}")

    rmw_frozen = rmw("FROZEN")
    rmw_free = rmw("FREE")

    for arm in ("ANTIC2", "ANTIC2R"):
        u = arm + "-U"
        lines.append("")
        lines.append(f"=== {arm} (U twin {u}) ===")
        p1 = vec("W", arm, "onsetE") - vec("W", "FROZEN", "onsetE")
        p2 = vec("W", arm, "sig") - vec("U", u, "sig")
        p3 = vec("W", arm, "plw") - vec("W", "FROZEN", "plw")
        p4 = vec("W", arm, "onsetE") - vec("W", "FREE", "onsetE")
        rep(f"{arm} P1 onsetE(W) arm-FROZEN", summ(p1))
        rep(f"{arm} P2 signature arm(W)-armU(U)", summ(p2), 4)
        rep(f"{arm} P3 past_last_winter(W) arm-FROZEN", summ(p3), 4)
        rep(f"{arm} P4 onsetE(W) arm-FREE", summ(p4))
        r1, r2_, r3, r4 = (res[f"{arm} P1 onsetE(W) arm-FROZEN"], res[f"{arm} P2 signature arm(W)-armU(U)"],
                           res[f"{arm} P3 past_last_winter(W) arm-FROZEN"], res[f"{arm} P4 onsetE(W) arm-FREE"])
        yes_ci = (r1["lo"] > 10) and (r2_["lo"] > 0) and (r3["lo"] > 0) and (r4["lo"] > 0)
        lines.append(f"  YES (P1 lo>+10, P2/P3/P4 lo>0): {yes_ci}  | parts: P1 lo>10 {r1['lo'] > 10}, "
                     f"P2 lo>0 {r2_['lo'] > 0} (mean>0 {r2_['mean'] > 0}), P3 lo>0 {r3['lo'] > 0} (mean>0 {r3['mean'] > 0}), "
                     f"P4 lo>0 {r4['lo'] > 0} (mean>0 {r4['mean'] > 0})")
        res[f"{arm} YES"] = yes_ci
        # sig components for context
        lines.append(f"  signature W arm mean {np.nanmean(vec('W', arm, 'sig')):+.4f}; U twin mean "
                     f"{np.nanmean(vec('U', u, 'sig')):+.4f}")
        # 5 probes
        ao = vec("AO", arm, "autE") - vec("AO", "FROZEN", "autE")
        wo = vec("WO", arm, "onsetE") - vec("WO", "FROZEN", "onsetE")
        rep(f"{arm} 5a AO autumn-end E arm-FROZEN (AO gain)", summ(ao))
        rep(f"{arm} 5b WO onsetE arm-FROZEN (WO gain)", summ(wo))
        rep(f"{arm} 5c AO gain - WO gain", summ(ao - wo))
        # 6 curve
        c = vec("W", arm, "onsetE") - vec("W", arm, "onsetE", "_snap750k")
        rep(f"{arm} 6 onsetE(W) 1M - snap750k", summ(c))
        for tg in ("_snap250k", "_snap500k", "_snap750k", ""):
            lines.append(f"  onsetE(W) {arm}{tg or ' 1M'}: mean of seeds {np.nanmean(vec('W', arm, 'onsetE', tg)):.2f}")
        # 7 home battery
        rm = rmw(arm)
        for k in ("home", "A5s", "R2"):
            a = np.array([rm[s][k] for s in SEEDS])
            fz = np.array([rmw_frozen[s][k] for s in SEEDS])
            fr = np.array([rmw_free[s][k] for s in SEEDS])
            rep(f"{arm} 7 {k} arm-FROZEN", summ(a - fz), 4)
            rep(f"{arm} 7 {k} arm-FREE", summ(a - fr), 4)
            lines.append(f"  {k} means: arm {a.mean():.4f}, FROZEN {fz.mean():.4f}, FREE {fr.mean():.4f}")
        # 8 felt hunger
        hl = vec("W", arm, "h_late")
        hc = vec("W", arm, "h_calm")
        hlu = vec("U", u, "h_late")
        rep(f"{arm} 8a h late - h calm (W)", summ(hl - hc), 4)
        rep(f"{arm} 8b h late (W) - h late ({u} in U)", summ(hl - hlu), 4)
        lines.append(f"  h means W: late {np.nanmean(hl):.4f} calm {np.nanmean(hc):.4f} early "
                     f"{np.nanmean(vec('W', arm, 'h_early')):.4f} winter {np.nanmean(vec('W', arm, 'h_winter')):.4f}"
                     f" other {np.nanmean(vec('W', arm, 'h_other')):.4f}; U late {np.nanmean(hlu):.4f} "
                     f"(U seeds with late phase: {int((~np.isnan(hlu)).sum())})")
        # 9 memory weights
        w4, w9 = memw(arm)
        u4, u9 = memw(u)
        rep(f"{arm} 9 mem_w[4] (a) arm", summ(w4), 3)
        rep(f"{arm} 9 mem_w[9] (a~) arm", summ(w9), 3)
        rep(f"{u} 9 mem_w[4] (a) U twin", summ(u4), 3)
        rep(f"{u} 9 mem_w[9] (a~) U twin", summ(u9), 3)
        rep(f"{arm} 9 mem_w[4] arm - U twin", summ(w4 - u4), 3)
        rep(f"{arm} 9 mem_w[9] arm - U twin", summ(w9 - u9), 3)
        # 10 deaths outside winter
        dfield = vec("W", arm, "dow_field")
        drule = vec("W", arm, "dow_rule")
        mism = sum(S("W", arm)[s].get("dow_mismatch", 0) for s in SEEDS)
        dfz = vec("W", "FROZEN", "dow_rule")
        rep(f"{arm} 10 died outside winter share arm(field)-FROZEN(rule)", summ(dfield - dfz), 4)
        lines.append(f"  share means: arm field {np.nanmean(dfield):.4f}, arm rule {np.nanmean(drule):.4f} "
                     f"(field vs rule mismatched lives: {mism}), FROZEN rule {np.nanmean(dfz):.4f}")

    lines.append("")
    lines.append("=== between arms ===")
    rep("ANTIC2R - ANTIC2 P1 onsetE(W)", summ(vec("W", "ANTIC2R", "onsetE") - vec("W", "ANTIC2", "onsetE")))
    rep("ANTIC2R - ANTIC2 P3 past_last_winter(W)", summ(vec("W", "ANTIC2R", "plw") - vec("W", "ANTIC2", "plw")), 4)
    rep("ANTIC2 - ANTIC P1 onsetE(W)", summ(vec("W", "ANTIC2", "onsetE") - vec("W", "ANTIC", "onsetE")))
    rep("ANTIC2 - ANTIC P3 past_last_winter(W)", summ(vec("W", "ANTIC2", "plw") - vec("W", "ANTIC", "plw")), 4)
    rep("ANTIC2R - ANTIC P1 onsetE(W)", summ(vec("W", "ANTIC2R", "onsetE") - vec("W", "ANTIC", "onsetE")))
    rep("ANTIC2R - ANTIC P3 past_last_winter(W)", summ(vec("W", "ANTIC2R", "plw") - vec("W", "ANTIC", "plw")), 4)

    lines.append("")
    lines.append("=== plain means in W (mean of 16 seed means) ===")
    for arm in ("FROZEN", "FREE", "ANTIC", "ANTIC2", "ANTIC2R"):
        on = vec("W", arm, "onsetE")
        pl = vec("W", arm, "plw")
        nlives = sum(S("W", arm)[s]["n"] for s in SEEDS)
        lines.append(f"  {arm:<8s} onsetE {np.nanmean(on):8.3f}   past_last_winter {np.nanmean(pl):.4f}   "
                     f"(lives {nlives}, seeds {len(SEEDS)})")

    lines.append("")
    bad = [c for c in counts_log if c[5] != 50 or c[4] != c[5]]
    lines.append(f"files read: {len(counts_log)}; files with lands != 50 or repeated lands: {len(bad)}")
    for c in bad:
        lines.append(f"  {c}")
    lines.append(f"numpy {np.__version__}, python {sys.version.split()[0]}, OPENBLAS_NUM_THREADS="
                 f"{os.environ.get('OPENBLAS_NUM_THREADS')}")
    txt = "\n".join(lines)
    print(txt)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "recompute_v217_blind_output.txt"), "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")


if __name__ == "__main__":
    main()
