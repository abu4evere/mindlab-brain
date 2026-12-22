"""Analyze the frozen 16-seed 3D Snake transfer pilot (`snake3d_pilot_all.json`)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

IN_PATH = Path(r"D:\mindlab\portable\output\snake3d_pilot\snake3d_pilot_all.json")
N_BOOT = 10_000


def _boot(diffs: np.ndarray, rng: np.random.Generator) -> tuple[float, float, float]:
    n = len(diffs)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    means = diffs[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(diffs.mean()), float(lo), float(hi)


def _verdict(lo: float, hi: float) -> str:
    if lo > 0.0:
        return "EVIDENCE OF TRANSFER (95% CI > 0)"
    if hi < 0.0:
        return "NEGATIVE TRANSFER (95% CI < 0)"
    return "INCONCLUSIVE (95% CI spans 0)"


def main() -> None:
    data = json.loads(IN_PATH.read_text(encoding="utf-8"))
    seeds = [str(s) for s in data["seeds"]]
    rng = np.random.default_rng(0)
    life_cap = float(data["life_steps"])

    pre_l51 = [data["per_seed"][s]["pretrain_2d"]["l51_80_apples"] for s in seeds]
    print(f"2D Pretraining (16 seeds x 80 lives): L51-80 mean apples = {np.mean(pre_l51):.2f}")

    gains = {}
    for board in ("cross_layer", "same_layer"):
        print(f"\n=== BOARD TYPE: {board} (16 seeds x 40 lives = 640 lives/arm) ===")
        t_prim, f_prim = [], []
        t_time, f_time = [], []
        t_app, f_app = [], []
        t_step, f_step = [], []
        t_cond_times, f_cond_times = [], []
        t_reasons = {r: 0 for r in ("wall", "self", "starved", "survived")}
        f_reasons = {r: 0 for r in ("wall", "self", "starved", "survived")}

        for s in seeds:
            tl = data["per_seed"][s][board]["trained"]
            fl = data["per_seed"][s][board]["fresh"]
            t_prim.append(np.mean([1.0 if l["initial_apple_reached"] else 0.0 for l in tl]))
            f_prim.append(np.mean([1.0 if l["initial_apple_reached"] else 0.0 for l in fl]))
            t_time.append(np.mean([float(l["first_apple_step"]) if l["first_apple_step"] is not None else life_cap for l in tl]))
            f_time.append(np.mean([float(l["first_apple_step"]) if l["first_apple_step"] is not None else life_cap for l in fl]))
            t_app.append(np.mean([l["apples_eaten"] for l in tl]))
            f_app.append(np.mean([l["apples_eaten"] for l in fl]))
            t_step.append(np.mean([l["steps"] for l in tl]))
            f_step.append(np.mean([l["steps"] for l in fl]))
            for l in tl:
                t_reasons[l["death_reason"]] = t_reasons.get(l["death_reason"], 0) + 1
                if l["first_apple_step"] is not None:
                    t_cond_times.append(l["first_apple_step"])
            for l in fl:
                f_reasons[l["death_reason"]] = f_reasons.get(l["death_reason"], 0) + 1
                if l["first_apple_step"] is not None:
                    f_cond_times.append(l["first_apple_step"])

        t_prim_a, f_prim_a = np.array(t_prim), np.array(f_prim)
        gains[board] = t_prim_a - f_prim_a

        for name, ta, fa in (
            ("PRIMARY initial_apple_reached", t_prim_a, f_prim_a),
            ("SEC time_to_first_apple(cens)", np.array(t_time), np.array(f_time)),
            ("SEC apples_eaten / life", np.array(t_app), np.array(f_app)),
            ("SEC survival steps / life", np.array(t_step), np.array(f_step)),
        ):
            m, lo, hi = _boot(ta - fa, rng)
            print(f"  {name:<30}: 2D-TR={ta.mean():7.4f} | FRESH={fa.mean():7.4f} | gain={m:+7.4f} [{lo:+7.4f}, {hi:+7.4f}]")
            if name.startswith("PRIMARY"):
                print(f"    -> {board} verdict: {_verdict(lo, hi)}")

        print(f"  Conditional median time (reached): 2D-TR={np.median(t_cond_times) if t_cond_times else float('nan'):.1f} (n={len(t_cond_times)}) | FRESH={np.median(f_cond_times) if f_cond_times else float('nan'):.1f} (n={len(f_cond_times)})")
        print(f"  Death counts (640 lives): 2D-TR={t_reasons} | FRESH={f_reasons}")

    inter = gains["cross_layer"] - gains["same_layer"]
    m_i, lo_i, hi_i = _boot(inter, rng)
    print("\n=== INTERACTION: cross_layer gain minus same_layer gain (PRIMARY) ===")
    print(f"  cross_gain={gains['cross_layer'].mean():+.4f} | same_gain={gains['same_layer'].mean():+.4f} | interaction={m_i:+.4f} [{lo_i:+.4f}, {hi_i:+.4f}]")
    print(f"  -> Interaction verdict: {_verdict(lo_i, hi_i)}")


if __name__ == "__main__":
    main()
