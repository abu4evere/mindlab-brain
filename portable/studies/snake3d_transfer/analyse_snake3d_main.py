"""Analysis of the frozen 3D Snake transfer main study (committed before any data).

Protocol: design/portable_brain/study_snake3d_transfer_main_frozen.md. Per seed, arm and board: whole-curve reach =
share of the 120 lives reaching either initial apple. Contrasts (paired by seed): gain_same (headline) and gain_cross =
2D-Snake - fresh; interaction = gain_cross - gain_same; spec_same and spec_cross = 2D-Snake - ButtonWorld; also
ButtonWorld - fresh. 10,000-draw percentile bootstrap over the 48 seeds with default_rng(0), all contrasts from the
same resampled seeds. Reading: 95% CI above 0 = transfer, spanning 0 = INCONCLUSIVE, below 0 = interference.
Secondaries: thirds (1-40, 41-80, 81-120); lives 81-120; neck reversals per opportunity (reversals / successful vertical
moves) per arm and third; layer changes per life; time to first apple (censored at 600); apples; steps; deaths by cause;
cumulative 3D steps.

  python portable/studies/snake3d_transfer/analyse_snake3d_main.py [OUT_DIR]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\mindlab\portable\output\snake3d_main")
SEEDS = list(range(600, 648))
ARMS = ("snake", "buttons", "fresh")
BOARDS = ("same_layer", "cross_layer")
THIRDS = ((1, 40), (41, 80), (81, 120))
B = 10_000


def load():
    return {s: json.loads((OUT / f"seed_{s}.json").read_text(encoding="utf-8")) for s in SEEDS}


def per_seed(D, board, arm, f, lo=1, hi=120):
    return np.array([f([l for l in D[s][board][arm] if lo <= l["life"] <= hi]) for s in SEEDS], float)


reach = lambda L: np.mean([l["initial_apple_reached"] for l in L])


def boot(contrasts):
    """contrasts: name -> per-seed array; all bootstrapped with the same resampled seeds."""
    idx = np.random.default_rng(0).integers(0, len(SEEDS), (B, len(SEEDS)))
    out = {}
    for k, v in contrasts.items():
        m = v[idx].mean(1)
        lo, hi = np.percentile(m, [2.5, 97.5])
        verdict = "TRANSFER (CI > 0)" if lo > 0 else ("INTERFERENCE (CI < 0)" if hi < 0 else "INCONCLUSIVE")
        out[k] = {"mean": float(v.mean()), "lo": float(lo), "hi": float(hi), "plus": int((v > 0).sum()),
                  "minus": int((v < 0).sum()), "verdict": verdict}
    return out


def main():
    D = load()
    assert sum(D[s]["board_mismatches"] for s in SEEDS) == 0
    R = {b: {a: per_seed(D, b, a, reach) for a in ARMS} for b in BOARDS}
    primary = boot({
        "gain_same (headline)": R["same_layer"]["snake"] - R["same_layer"]["fresh"],
        "gain_cross": R["cross_layer"]["snake"] - R["cross_layer"]["fresh"],
        "interaction": (R["cross_layer"]["snake"] - R["cross_layer"]["fresh"]) - (R["same_layer"]["snake"] - R["same_layer"]["fresh"]),
        "spec_same (snake - buttons)": R["same_layer"]["snake"] - R["same_layer"]["buttons"],
        "spec_cross (snake - buttons)": R["cross_layer"]["snake"] - R["cross_layer"]["buttons"],
        "buttons - fresh, same": R["same_layer"]["buttons"] - R["same_layer"]["fresh"],
        "buttons - fresh, cross": R["cross_layer"]["buttons"] - R["cross_layer"]["fresh"],
    })
    thirds = {}
    for lo, hi in THIRDS:
        T = {b: {a: per_seed(D, b, a, reach, lo, hi) for a in ARMS} for b in BOARDS}
        thirds[f"{lo}-{hi}"] = boot({f"{b}: snake - fresh": T[b]["snake"] - T[b]["fresh"] for b in BOARDS}
                                    | {f"{b}: snake - buttons": T[b]["snake"] - T[b]["buttons"] for b in BOARDS})
    rev = {}
    for b in BOARDS:
        for a in ARMS:
            for lo, hi in THIRDS:
                L = [l for s in SEEDS for l in D[s][b][a] if lo <= l["life"] <= hi]
                n_rev, n_opp = sum(l["neck_reversal"] for l in L), sum(l["vertical_opportunities"] for l in L)
                rev[f"{b} {a} {lo}-{hi}"] = {"reversals": n_rev, "opportunities": n_opp,
                                             "rate": n_rev / n_opp if n_opp else float("nan"),
                                             "layer_changes_per_life": float(np.mean([l["layer_changes"] for l in L]))}
    sec = {}
    for b in BOARDS:
        for a in ARMS:
            L = [l for s in SEEDS for l in D[s][b][a]]
            sec[f"{b} {a}"] = {
                "reach": float(np.mean([l["initial_apple_reached"] for l in L])),
                "apples": float(np.mean([l["apples_eaten"] for l in L])),
                "steps": float(np.mean([l["steps"] for l in L])), "cum_steps": int(sum(l["steps"] for l in L)),
                "time_to_first_apple_censored": float(np.mean([l["first_apple_step"] if l["first_apple_step"] is not None else 600 for l in L])),
                "deaths": {k: sum(l["death_reason"] == k for l in L) for k in ("wall", "self", "starved", "full", None)},
                "late_reach_81_120": float(np.mean([l["initial_apple_reached"] for l in L if l["life"] > 80]))}
    res = {"primary": primary, "thirds": thirds, "neck_reversal": rev, "secondary": sec,
           "pretrain": {s: {"snake_steps": D[s]["pretrain_2d"]["total_steps"], "button_steps": D[s]["pretrain_buttons"]["total_steps"]} for s in SEEDS}}
    (OUT / "analysis_main.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    f = lambda d: f"{d['mean']:+.4f} [{d['lo']:+.4f}, {d['hi']:+.4f}] (+{d['plus']}/-{d['minus']} seeds) {d['verdict']}"
    print("# 3D Snake transfer main study (frozen analysis)\n\n## Primary: whole-curve reach (48 seeds)")
    for k, v in primary.items():
        print(f"- {k}: {f(v)}")
    print("\n## Thirds")
    for t, d in thirds.items():
        for k, v in d.items():
            print(f"- {t} {k}: {f(v)}")
    print("\n## Neck reversal per opportunity")
    for k, v in rev.items():
        print(f"- {k}: {v['reversals']}/{v['opportunities']} = {v['rate']:.4f}; layer changes/life {v['layer_changes_per_life']:.2f}")
    print("\n## Secondary")
    for k, v in sec.items():
        print(f"- {k}: {v}")


if __name__ == "__main__":
    main()
