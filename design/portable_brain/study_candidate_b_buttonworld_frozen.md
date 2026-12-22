# Frozen Study Protocol: Candidate B ButtonWorld Non-Inferiority Check

**Status:** FROZEN BEFORE DATA (`candidate-b-bw-ni-frozen`)  
**Date:** 2026-12-21  
**Question:** Does Candidate B (`candidate/death-value-v1-2`, brain code at commit `6f071145`) avoid a ButtonWorld survival drop of more than `5` percentage points relative to the unchanged Baseline (`master` at commit `65b051e3`)?

---

## 1. Frozen Arms & Environment
- **Baseline arm:** `D:\mindlab` (`master` commit `65b051e3`, Curiosity v1.1 unchanged).
- **Candidate B arm:** `D:\mindlab-candidate` (`candidate/death-value-v1-2`, brain + ButtonWorld code verified byte-identical to `6f071145`).
- **Parameter counts (both arms):** `6,777` shared + `3,756` ButtonWorld-specific = `10,533` total.
- **Environment:** `ButtonWorld()` (`5` buttons, `6` lamps, `1` hunger need, `3,000` steps/life).
- **Seeds:** Exactly `160` fresh seeds **`300..459`**, `5` lives per seed (`800` lives per arm; life seed `(s * 1000) + k` for `k in 0..4`).
- **Exclusions & stopping rule:**
  - The `24` pilot seeds (`100..107`, `200..215`) are excluded completely.
  - All `160` fresh seeds (`300..459`) are used.
  - **No peeking, no early stopping, and no adding seeds.**

---

## 2. Primary Outcome & Pass Rule (Frozen Before Data)
- **Primary unit:** One paired survival difference per seed `s in 300..459`:
  `d_s = mean(survived_candidate[s]) - mean(survived_baseline[s])`
- **Bootstrap:** Non-parametric paired percentile bootstrap (`10,000` resamples over the `160` seed differences, `np.random.default_rng(0)`):
  - `lb_1s_95 = percentile(boot_means, 5.0)` *(one-sided 95% lower bound)*
  - `ub_1s_95 = percentile(boot_means, 95.0)` *(one-sided 95% upper bound)*
  - `ci_2s_95 = [percentile(boot_means, 2.5), percentile(boot_means, 97.5)]` *(two-sided 95% interval, reported for context only — NOT a second pass rule)*
- **Margin:** `-0.05` (`-5.0` percentage points).
- **Three-outcome verdict:**
  1. **PASS:** `lb_1s_95 >= -0.05`
  2. **HARM BEYOND TOLERANCE:** `ub_1s_95 < -0.05`
  3. **INCONCLUSIVE:** `lb_1s_95 < -0.05` and `ub_1s_95 >= -0.05`

---

## 3. Secondary Context Metrics (Descriptive Only)
- `full_cov` (fraction of lives trying all `5` buttons)
- `felt_mean` (mean felt badness)
- `meals` (mean meals per life)
- `v_mean` and `v_min` (mean and extreme value estimates; note extreme value estimates shrank substantially in pilot checks without asserting strict theoretical boundedness).

---

## 4. Verification & Freeze Rule
- Leave `D:\mindlab` (`master` at `65b051e3`) completely unchanged.
- Record an independent blind recompute (`recompute_bw_ni.md`) from `bw_ni_all.json` before reporting the final verdict.
