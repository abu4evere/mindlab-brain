"""V2-21's frozen analysis (questions.md, V221-frozen), written and committed before any study data.
Seed bootstrap: per-seed means, 10,000 resamples of the 16 seeds (numpy default_rng(0)), 2.5 / 97.5 percentiles.
  python analyse_v221.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
READ = HERE / "output" / "read"
BRAINS = ("FROZEN", "FREE", "ANTIC2", "ANTIC2R")
WORLDS = ("W", "HOME")
SEEDS = range(1, 17)


def boot(per_seed):
    x = np.array([v for v in per_seed.values() if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return None
    rng = np.random.default_rng(0)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x))}


def lives(brain, world, seed):
    p = READ / f"{world}_{brain}_{seed}.jsonl"
    if not p.exists():
        return []
    out = {}
    for line in open(p):
        if line.strip():
            d = json.loads(line)
            out[d["land"]] = d
    return list(out.values())


def steps(brain, seed, worlds=WORLDS, sampled_only=True):
    for world in worlds:
        for lf in lives(brain, world, seed):
            for s in lf["steps"]:
                if not sampled_only or s.get("sampled", True):
                    yield s


def mean_or_none(vals):
    vals = [v for v in vals if v is not None]
    return float(np.mean(vals)) if vals else None


def cos_w0_wc(brain, seed):
    sys.path.insert(0, str(HERE))
    import v221
    v221.configure(seed, "W")
    net, _ = v221.load(brain, seed)
    a = net.p["W0"].reshape(-1)
    b = net.p["Wc"].reshape(-1)
    a, b = np.where(a > 0, a, 0.0), np.where(b > 0, b, 0.0)
    n = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / n) if n > 0 else 0.0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"counts": {}, "q1a": {}, "q1b": {}, "pos_ctrl": {}, "q2": {}, "secondary": {}}
    for b in BRAINS:
        for w in WORLDS:
            ls = [lf for s in SEEDS for lf in lives(b, w, s)]
            res["counts"][f"{b}_{w}"] = {"lives": len(ls), "readings": sum(len(lf["steps"]) for lf in ls),
                                         "seeds": len({lf["seed"] for lf in ls})}
    # Q1a: hunger share at food cells, late autumn minus calm, ANTIC2R - FROZEN (world W)
    def share_diff(brain, seed):
        st = list(steps(brain, seed, ("W",)))
        late = mean_or_none([s.get("hshare") for s in st if s["phase"] == "late"])
        calm = mean_or_none([s.get("hshare") for s in st if s["phase"] == "calm"])
        return None if late is None or calm is None else late - calm
    sd = {b: {s: share_diff(b, s) for s in SEEDS} for b in ("ANTIC2R", "FROZEN", "ANTIC2", "FREE")}
    res["q1a"] = {"ANTIC2R-FROZEN": boot({s: None if sd["ANTIC2R"][s] is None or sd["FROZEN"][s] is None
                                           else sd["ANTIC2R"][s] - sd["FROZEN"][s] for s in SEEDS}),
                  "per_brain": {b: boot(sd[b]) for b in sd}}
    res["q1a"]["yes"] = bool(res["q1a"]["ANTIC2R-FROZEN"] and res["q1a"]["ANTIC2R-FROZEN"]["lo"] > 0)
    # Q1b: ANTIC2R, W, memory-only autumn steps
    q = {}
    off = {}
    nq = {}
    for s in SEEDS:
        recs = [x["q1b"] for x in steps("ANTIC2R", s, ("W",), sampled_only=False) if "q1b" in x]
        nq[s] = len(recs)
        q[s] = mean_or_none([r["d_unplug"] - r["d_ctrl"] for r in recs if r["d_unplug"] is not None and r["d_ctrl"] is not None])
        off[s] = mean_or_none([r["d_off"] for r in recs])
    res["q1b"] = {"unplug_minus_ctrl": boot(q), "d_unplug": boot({s: mean_or_none(
        [x["q1b"]["d_unplug"] for x in steps("ANTIC2R", s, ("W",), sampled_only=False) if "q1b" in x]) for s in SEEDS}),
        "all_feelings_off": boot(off), "steps_per_seed": nq}
    res["q1b"]["yes"] = bool(res["q1b"]["unplug_minus_ctrl"] and res["q1b"]["unplug_minus_ctrl"]["lo"] > 0)
    # positive control
    for b in BRAINS:
        res["pos_ctrl"][b] = boot({s: mean_or_none([x.get("pos_ctrl") for x in steps(b, s)]) for s in SEEDS})
    res["pos_ctrl_pass"] = all(res["pos_ctrl"][b] and res["pos_ctrl"][b]["lo"] > 0 for b in BRAINS)
    # Q2 per brain, worlds pooled, then each world
    for b in BRAINS:
        for wset, label in ((WORLDS, "pooled"), (("W",), "W"), (("HOME",), "HOME")):
            c1, c2, c2c0, c2c1 = {}, {}, {}, {}
            need, cur = [], []
            for s in SEEDS:
                st = list(steps(b, s, wset))
                c1[s] = mean_or_none([x.get("c1") for x in st])
                sat = [x for x in st if x.get("sated")]
                c2[s] = mean_or_none([x["tw"] - x["tw_z"] for x in sat if x.get("tw") is not None and x.get("tw_z") is not None])
                c2c0[s] = mean_or_none([x.get("c2_c0") for x in sat])
                c2c1[s] = mean_or_none([x.get("c2_c1") for x in sat])
                need += [x["tgt_need"] for x in sat if "tgt_need" in x]
                cur += [x["tgt_curious"] for x in sat if "tgt_curious" in x]
            r = {"C1": boot(c1), "C2": boot(c2), "C2_c0": boot(c2c0), "C2_c1": boot(c2c1),
                 "need_share": float(np.mean(need)) if need else None,
                 "curious_share": float(np.mean(cur)) if cur else None, "sated_steps": len(need)}
            r["C1_pass"] = bool(r["C1"] and r["C1"]["lo"] > 0)
            r["C2_pass"] = bool(r["C2"] and r["C2"]["lo"] > 0)
            r["C3_pass"] = r["need_share"] is not None and r["need_share"] < 0.5
            r["C4_applies"] = r["curious_share"] is not None and r["curious_share"] >= 0.5
            if label == "pooled":
                cosv = [cos_w0_wc(b, s) for s in SEEDS]
                r["cos_W0_Wc"] = float(np.mean(cosv))
                r["C4_pass"] = bool(r["cos_W0_Wc"] < 0.5 and r["C2_c0"] and r["C2_c0"]["lo"] > 0
                                    and r["C2_c1"] and r["C2_c1"]["lo"] > 0)
                r["candidate"] = bool(r["C1_pass"] and r["C2_pass"] and r["C3_pass"]
                                      and (r["C4_pass"] if r["C4_applies"] else True))
                r["label"] = ("own-goal candidate" if r["candidate"] else
                              "cached need prior" if not r["C3_pass"] else
                              "cached curiosity prior" if r["C4_applies"] and not r["C4_pass"] else "not a candidate")
            res["q2"].setdefault(b, {})[label] = r
        # secondaries
        sec = {}
        for key, fn in (("W0-_kl", lambda x: x.get("w0m_kl")),
                        ("C2_centre", lambda x: x.get("c2_centre")), ("C2_ring", lambda x: x.get("c2_ring")),
                        ("W0+bias_minus_geometry", lambda x: None if x.get("w0b_tw") is None or x.get("geo_tw") is None
                         else x["w0b_tw"] - x["geo_tw"]),
                        ("C2_detour", lambda x: None if not x.get("blocked") or x.get("tw") is None or x.get("tw_z") is None
                         else x["tw"] - x["tw_z"]),
                        ("C1_dpi", lambda x: x.get("c1_dpi"))):
            sec[key] = boot({s: mean_or_none([fn(x) for x in steps(b, s) if (key == "C1_dpi" or x.get("sated"))]) for s in SEEDS})
        res["secondary"][b] = sec
    res["candidates"] = [b for b in BRAINS if res["q2"][b]["pooled"]["candidate"]]
    (HERE / "output" / "analysis.json").write_text(json.dumps(res, indent=1))

    def f(d):
        return "n/a" if not d else f"{d['mean']:+.4f} [{d['lo']:+.4f}, {d['hi']:+.4f}] (n {d['n']})"
    L = ["# V2-21 analysis (frozen script)", "",
         f"**Positive control (the reader works): {'PASS' if res['pos_ctrl_pass'] else 'FAIL'}** — "
         + "; ".join(f"{b} {f(res['pos_ctrl'][b])}" for b in BRAINS),
         f"**Q1a (hunger share at food, late autumn − calm), ANTIC2R − FROZEN: {f(res['q1a']['ANTIC2R-FROZEN'])} -> "
         f"{'YES' if res['q1a']['yes'] else 'no'}**",
         f"**Q1b (memory unplugged − L2-matched control), ANTIC2R autumn memory-only steps: "
         f"{f(res['q1b']['unplug_minus_ctrl'])} -> {'YES' if res['q1b']['yes'] else 'no'}**",
         f"- Q1b unplug alone {f(res['q1b']['d_unplug'])}; all feelings off {f(res['q1b']['all_feelings_off'])}; "
         f"steps per seed {res['q1b']['steps_per_seed']}",
         f"- Q1a per brain (late − calm): " + "; ".join(f"{b} {f(v)}" for b, v in res["q1a"]["per_brain"].items()),
         "", f"**Own-goal candidates: {res['candidates'] or 'none'}**", "",
         "| brain | C1 moves him | C2 outlives the need | need share | curious share | cos(W0+,Wc+) | C2 c=0 | C2 c=1 | label |",
         "|---|---|---|---|---|---|---|---|---|"]
    for b in BRAINS:
        r = res["q2"][b]["pooled"]
        L.append(f"| {b} | {f(r['C1'])} | {f(r['C2'])} | {r['need_share'] if r['need_share'] is None else round(r['need_share'], 3)} | "
                 f"{r['curious_share'] if r['curious_share'] is None else round(r['curious_share'], 3)} | {r['cos_W0_Wc']:.3f} | "
                 f"{f(r['C2_c0'])} | {f(r['C2_c1'])} | {r['label']} |")
    L += ["", "## Per world"]
    for b in BRAINS:
        for w in WORLDS:
            r = res["q2"][b][w]
            L.append(f"- {b} {w}: C1 {f(r['C1'])}; C2 {f(r['C2'])}; need {r['need_share']}; curious {r['curious_share']}; "
                     f"sated steps {r['sated_steps']}")
    L += ["", "## Secondaries"]
    for b in BRAINS:
        L.append(f"- {b}: " + "; ".join(f"{k} {f(v)}" for k, v in res["secondary"][b].items()))
    L += ["", "## Counts", "- " + "; ".join(f"{k}: {v['lives']} lives, {v['readings']} readings, {v['seeds']} seeds"
                                            for k, v in res["counts"].items())]
    (HERE / "output" / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
