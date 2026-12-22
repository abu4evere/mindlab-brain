# Findings: Candidate B ButtonWorld Non-Inferiority Check

**Frozen Protocol:** [study_candidate_b_buttonworld_frozen.md](file:///D:/mindlab-candidate/design/portable_brain/study_candidate_b_buttonworld_frozen.md) (`candidate-b-bw-ni-frozen`)  
**Comparison:** Candidate B (`candidate/death-value-v1-2`, brain at `6f071145`) vs. untouched Baseline (`master` at `65b051e3`)  
**Seeds:** `160` fresh seeds `300..459` × `5` lives/seed = **`800` lives/arm** (`24` pilot seeds `100..107`, `200..215` excluded; no peeking, no early stopping, no extra seeds).

---

## 1. Primary Outcome (`survived`, Frozen Pass Rule)

- **Baseline survival:** `595 / 800` (**`74.38%`** / `0.7438`)
- **Candidate B survival:** `639 / 800` (**`79.88%`** / `0.7987`)
- **Paired survival difference (`CAND_B - BASE` across `160` seeds):** **`+0.0550` (`+5.50 pp`)**, paired SD `0.2774`, SE `0.0219`
- **One-sided 95% lower bound (`5th` bootstrap percentile):** **`+0.0188` (`+1.88 pp`)** (margin: `-0.0500` / `-5.00 pp`)
- **One-sided 95% upper bound (`95th` bootstrap percentile):** **`+0.0913` (`+9.13 pp`)**
- **Two-sided 95% CI (context only, not a second pass rule):** **`[+0.0125, +0.0975]`** (`[+1.25, +9.75] pp`)

### Verdict
**PASS** — the one-sided 95% lower bound (`+1.88 pp`) is well above the `-5.00 pp` margin (and in fact lies above `0`). Candidate B rules out a survival drop of more than `5` percentage points in ButtonWorld.

---

## 2. Secondary Context Metrics (Descriptive Only)

| Metric | Baseline | Candidate B | Paired Diff (`CAND_B - BASE`) | 2-Sided 95% Bootstrap CI |
|---|---:|---:|---:|---:|
| Full button coverage | 0.9200 | **0.9600** | +0.0400 | [+0.0163, +0.0638] |
| Mean felt badness | 0.1128 | **0.0937** | -0.0192 | [-0.0349, -0.0034] |
| Mean meals | 151.12 | **170.90** | +19.77 | [+8.80, +31.26] |
| `Value` mean | +3.11 | +1.90 | -1.21 | [-1.49, -0.95] |
| `Value` min (seed-level mean / overall) | -12.94 / -60.99 | **-5.03 / -21.00** | +7.92 | [+6.63, +9.35] |

- **Note on `Value` extremes:** Extreme negative `Value` estimates shrank substantially (seed-level minimum mean `-12.94 → -5.03`, overall worst single-step `v_min` `-60.99 → -21.00`), though rare nonlinear TD overshoots still occur.
- **`master` (`65b051e3`) remains unchanged** pending the creator's decision on merging `candidate/death-value-v1-2`.
