# Curiosity v1.1 Check — Part A Findings (REAL vs SHAM)

**Frozen protocol:** [`study_curiosity_check_partA_frozen.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_partA_frozen.md) (tag `curiosity-v1-1-partA-frozen`, code commit `e48ba2ca`, 127 tests passing including bit-for-bit probe invariance).
**Config:** Default `Config()` (`lp_window=20`, `reward_scale=10.0`, `d_z=24`, `hidden=32`, `lr=1e-3`).
**Verified parameter counts:** `6,777` shared core + `3,756` body-specific bundle = `10,533` total.
**Data:** 16 paired seeds (`100..115`), 5 reshuffled `ButtonWorld(5, 6, 3000)` lives each, run locally at Idle priority (`portable/output/curiosity_v1_1_partA/partA_all.json`, gitignored).
**Blind recompute:** [`recompute_partA.md`](file:///D:/mindlab/portable/studies/curiosity_partA/recompute_partA.md) — matches [`analyse_partA.py`](file:///D:/mindlab/portable/studies/curiosity_partA/analyse_partA.py) on every number and verdict.

---

## Summary of A1–A6 Verdicts

| Rule | Check | Point Estimate | 95% Bootstrap CI | Qualifying / Counts | Verdict |
|---|---|---|---|---|---|
| **A1** | REAL `lp_sum > 0` | `2508.78` | `[2056.88, 2985.32]` | `16/16` seeds `lp_pos_steps > 0` | **PASS** |
| **A2** | REAL > SHAM (`lp_mean`) | `0.1989` vs `0.0233` (diff `+0.1757`) | `[+0.1446, +0.2104]` | `16/16` pairs `REAL > SHAM` | **PASS** |
| **A3** | SHAM near zero | `0.0233` (`0.1169x` REAL) | — | `lp_pos_frac = 0.0119`, `max_felt = 3.852` | **PASS** |
| **A4** | Within-life switch mastery -> fade | `lp_early = 0.3051` -> `lp_late = 0.8056` (diff `+0.5005`) | `[+0.0889, +1.0367]` | `N_vis = 16/16`, `N_mast = 13/16` (excl: `106, 109, 112`) | **FAIL** |
| **A5** | Predictor learns lamp-switch control | `e_action_lamps(switch) = 0.0794` | `[0.0752, 0.0838]` | `N_qual = 16/16` (excl: `none`); **fails `< 0.05`**, all other A5 checks pass `16/16` | **FAIL** |
| **A6** | Decision flips REAL vs SHAM | `REAL = 0.0322`, `SHAM = 0.0060` (`0.1876x`) | diff `[+0.0206, +0.0320]` | `16/16` REAL seeds `> 0`; SHAM `<= 0.05` & `<= 0.25x` | **PASS** |

---

## Detailed Breakdown & Observations

### 1. REAL vs SHAM (A1, A2, A3, A6) — All PASS
- Curiosity v1.1 fires strongly in REAL (`lp_mean = 0.1989`, `2508.78` total per 5-life seed) and stays low in SHAM (`lp_mean = 0.0233`, `11.7%` of REAL, `1.19%` of steps positive).
- Curiosity reaches decisions in all `16/16` REAL seeds (`3.22%` of steps flipped vs zero-bonus shadow re-plan), while SHAM flips only `0.60%` of steps (`18.8%` of REAL, well under both the `5%` absolute cap and `25%` relative cap).

### 2. A4 (Within-life switch mastery then fade) — FAIL (curiosity rose instead of fading)
- All `16/16` seeds had `>= 1` switch reaching `V >= 200` visits (`124` switches total), and `13/16` seeds (`N_mast = 13 >= 10`, `48` mastered switches; excluded `106, 109, 112`) met the raw lamp-error mastery prerequisite (`e_late <= 0.5 * e_init`, `e_late <= 0.05`, and both late sub-blocks `<= 0.05`).
- However, on those `13` mastered seeds, curiosity **increased** from `W_early` (`41..120`, `lp_sig = 0.3051`) to `W_late` (`161..200`, `lp_sig = 0.8056`, ratio `2.64x`, paired diff `+0.5005`, 95% CI `[+0.0889, +1.0367]`). `lp_bonus` showed the same pattern (`0.3014 -> 0.8003`).
- *Why (diagnosis, no tuning):* Once Bob masters a switch, he may still visit it in new `region` buckets (as `h_slow` moves or prototypes shift) or `e_blind` rises as Bob's policy stabilizes, triggering late-life `lp_sig` bursts even when `e_action_lamps <= 0.05`.
- Diagnostic across-life `lp_mean_per_life` (lives 1–5): `[0.1940, 0.1455, 0.2154, 0.2322, 0.1698]`.

### 3. A5 (Matched snapshot probes — predictor control) — FAIL on `< 0.05` lamp MSE only
- `N_qual = 16/16` seeds reached `step >= 1000` (no exclusions).
- **What failed:** Late `mean(e_action_lamps(switch)) = 0.0794` (95% CI `[0.0752, 0.0838]`), which is above the frozen `< 0.05` threshold.
- **What passed (`16/16` seeds):**
  - `switch` improved strongly over `step = 1` (`0.2522 -> 0.0794`, diff `-0.1728`, 95% CI `[-0.2019, -0.1475]`).
  - `switch` beat the blind predictor (`e_blind_lamps - e_action_lamps = +0.0447`, `[+0.0388, +0.0504]`; `explained_lamps = 0.2762`, `[0.2398, 0.3099]`, `16/16` seeds `> 0`).
  - **`noise` manipulation check passed:** `noise` flipped exactly 1 lamp on `2091/2091` (`100%`) of probe transitions (distributed `[198, 218, 232, 221, 270, 228]` across lamps `0..5` at `step >= 1000`), and `e_action_lamps(noise) = 0.1915` (`[0.1815, 0.2009]`, well above `0.10` and the `5/36 ≈ 0.1389` Bayes floor).
  - `switch` beat `noise` on both error (`-0.1121`, `[-0.1225, -0.1014]`, `16/16`) and explained share (`+0.2850`, `[+0.2392, +0.3269]`, `16/16`).
- **Separate descriptive natural-visit breakdown (REAL, 16 seeds total):**
  - `switch`: `84,163` visits, `lp_per_visit = 0.1775` (late `0.1754`), `7,499` positive steps.
  - `feeder`: `50,910` visits, `lp_per_visit = 0.2774` (late `0.2497`), `4,523` positive steps.
  - `noise`: `15,325` visits, `lp_per_visit = 0.0307` (late `0.0156`), `240` positive steps.
  - `nothing`: `51,209` visits, `lp_per_visit = 0.2071` (late `0.1912`), `3,224` positive steps. (Note: `nothing` earns substantial live `lp_sig` despite deterministic zero-change physics, consistent with the blind-decline residual when Bob's habits change.)
