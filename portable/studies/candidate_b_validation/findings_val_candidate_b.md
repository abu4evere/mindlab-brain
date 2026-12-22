# Candidate B Validation Findings (`candidate/death-value-v1-2` vs. Baseline `master`)

**Date:** 2026-12-21  
**Design:** `16` fresh paired seeds (`200..215`) running the literal `D:\mindlab` `master` Baseline vs. the literal `D:\mindlab-candidate` Candidate `B` (`Value` terminal mask on bodily failure `obs.done and max(needs) >= 1.0 - 1e-9` + uniform `Value` replay, keeping prioritized replay for `ActionModel + NeedHead`).

---

## 1. ButtonWorld (`16` seeds × `5` lives = `80` lives/arm)

| Metric | Baseline | Candidate B | Paired Diff (`CAND_B - BASE`) | 95% Bootstrap CI |
|---|---:|---:|---:|---:|
| Full button coverage | 0.9000 | **0.9500** | +0.0500 | [-0.0250, +0.1500] |
| Survival rate | 0.7875 | 0.7750 | -0.0125 | [-0.1375, +0.1375] |
| Mean felt badness | 0.1067 | **0.0965** | -0.0102 | [-0.0575, +0.0266] |
| Mean meals | 137.76 | **165.03** | **+27.26** | **[+7.17, +49.29]** |
| `Value` mean | +3.02 | +1.93 | -1.09 | [-1.67, -0.47] |
| `Value` min (overall / seed mean) | -20.39 / -10.79 | **-11.94 / -4.76** | +6.04 (seed min) | [+3.69, +8.41] |

- On fresh seeds `200..215`, coverage **rose** (`90.0% → 95.0%`), meals rose clearly (`+27.26` `[+7.17, +49.29]`), and survival was unchanged (`-1` life out of `80`, CI `[-13.75, +13.75] pp`).

---

## 2. SnakeWorld (`16` seeds × `80` lives = `1,280` lives/arm)

| Block | Metric | Baseline | Candidate B | Paired Diff (`CAND_B - BASE`) | 95% Bootstrap CI |
|---|---|---:|---:|---:|---:|
| **L1–20** | Mean steps | 123.87 | 119.66 | -4.21 | [-24.49, +17.32] |
| | Mean apples (max) | 0.48 (4) | **2.57 (19)** | **+2.10** | **[+1.53, +2.78]** |
| | Early wall `<15` steps | 7.8% | 7.8% | 0.0% | [-4.7%, +4.7%] |
| | `v_mean` (`v_min`) | -11.24 (-196.58) | -1.26 (-9.35) | +9.99 | [+2.48, +17.88] |
| **L21–50** | Mean steps | 114.41 | **174.43** | **+60.02** | **[+29.88, +91.52]** |
| | Mean apples (max) | 0.65 (4) | **6.66 (41)** | **+6.00** | **[+4.17, +8.22]** |
| | Early wall `<15` steps | 7.3% | **1.7%** | -5.6% | [-13.5%, +0.2%] |
| | `v_mean` (`v_min`) | -6.87 (-282.57) | -1.53 (-10.73) | +5.34 | [-8.06, +18.22] |
| **L51–80** | Mean steps | 114.35 | **222.54** | **+108.19** | **[+55.46, +165.73]** |
| | Mean apples (max) | 0.85 (10) | **7.83 (35)** | **+6.98** | **[+4.59, +9.66]** |
| | Early wall `<15` steps | 10.0% | **3.1%** | -6.9% | [-15.8%, +0.2%] |
| | Starved rate | 48.7% | **7.5%** | **-41.2%** | **[-59.0%, -24.6%]** |
| | `v_mean` (`v_min`) | -4.78 (-482.37) | **-1.92 (-12.28)** | +2.87 | [-20.92, +27.92] |

---

## 3. Honest Assessment & Caveats
1. **Why `v_min` can still dip slightly below `-10` (`-11.94` in ButtonWorld, `-12.28` in SnakeWorld vs. `-482.37` Baseline):**
   - The `[-10, +10]` telescoping bound holds for the *true* discounted return of `10 * (felt_before - felt_after)` alone.
   - In practice, `Value` is a nonlinear `MLP([24, 32, 1])` trained with online TD(0) + Adam (`lr=1e-3`), which can overshoot by ~1–2 points on rare transitions. Importantly, the runaway TD divergence (`-20.4` in ButtonWorld, `-482.4` in SnakeWorld) is gone.
2. **Self-collisions in SnakeWorld (`47.1%` in L51–80 vs `18.5%` Baseline):**
   - Because Bob eats `9.2×` more apples (`7.83` vs `0.85`), he grows much longer and rarely starves (`7.5%` vs `48.7%`). Whether those self-collisions come from `depth=3` lookahead or something else in `Encoder`/`ActionModel` is not yet tested.
3. **Typical vs. Peak:** The 16 Candidate `B` seeds ranged from `1.83` (`seed=202`) to `21.43` (`seed=200`) apples/life in L51–80, with middle seeds `seed=205` (`5.90`) and `seed=208` (`6.30`).

---

**Note (22 Dec 2026, appended; nothing above changed):** this test had no frozen plan. For what purely random moves score on the same lands, see `portable/studies/random_floor/findings.md`.
