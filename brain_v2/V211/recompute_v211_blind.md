# V2-11 Blind Recompute Report

**Target:** `D:\mindlab\brain_v2\V211`  
**Script:** `C:\Users\User\.gemini\antigravity\brain\4b197cd6-ada5-4b5d-9416-34d936556ef5\scratch\rc211.py`  
**Python:** `D:\mindlab\exam_crafter\.venv\Scripts\python.exe` (numpy-only recompute from raw files)

---

## 1. Raw File & Integrity Verification

All expected raw files are present and complete:

| Dataset | Expected | Found | Completeness Check |
|---|---:|---:|---|
| `home/RMW_{BEST,FREE,CAPACITY-CTRL,SEP-HEAD,FROZEN-SHARED}_{1..8}.json` | 40 | 40 | All have 50 `BARE.body`, 50 `BARE.planner`, and 36 `R2.planner.disturbed` entries |
| `output/eval_{FREE,CAPACITY-CTRL,SEP-HEAD}_{1..8}_{50,150,250}.jsonl` + `eval_BEST_{1..8}_0.jsonl` | 80 | 80 | All have 200 lives with unique Crafter seeds `300001–300200` |
| `home/bp/{L2,R2,R5d,M2,M2e,G2,A2,A5s}_{arm}_{1..8}.json` | 320 | 320 | All 8 tests × 5 arms × 8 seeds present |
| `output/{FREE,CAPACITY-CTRL,SEP-HEAD}_{1..8}_log.json` | 24 | 24 | Each has exactly 1 `ckpt == 250000` entry |

**Schema note:** Unique achievement keys observed across all 80 Crafter eval files are `['collect_drink', 'collect_wood', 'defeat_skeleton', 'defeat_zombie', 'eat_cow', 'wake_up']`. The cow achievement key in the raw JSONL records is `eat_cow` (standard Crafter naming; `defeat_cow` does not appear).

---

## 2. Home World (Mind Lab) — 250k

Paired per-seed bootstrap (10,000 resamples, `np.random.default_rng(0)`, 95% percentile CI):

### 2.1 Arm Means [95% CI]

| Arm | `home` (`BARE.body`) | `A5s` (`BARE.planner`) | `R2` (`R2.planner.disturbed`) |
|---|---:|---:|---:|
| `BEST` | `0.9900` `[0.9825, 0.9975]` | `0.8175` `[0.7975, 0.8350]` | `1.0000` `[1.0000, 1.0000]` |
| `FREE` | `0.0050` `[0.0000, 0.0125]` | `0.0025` `[0.0000, 0.0075]` | `0.9340` `[0.9062, 0.9583]` |
| `CAPACITY-CTRL` | `0.0125` `[0.0025, 0.0225]` | `0.0075` `[0.0025, 0.0150]` | `0.9792` `[0.9549, 0.9965]` |
| `SEP-HEAD` | `0.9900` `[0.9825, 0.9975]` | `0.8175` `[0.7975, 0.8350]` | `1.0000` `[1.0000, 1.0000]` |
| `FROZEN-SHARED` | `0.9900` `[0.9825, 0.9975]` | `0.8250` `[0.7825, 0.8725]` | `0.9965` `[0.9896, 1.0000]` |

### 2.2 Paired Home Contrasts (Δ [95% CI])

| Contrast | `home` | `A5s` | `R2` |
|---|---:|---:|---:|
| `SEP-HEAD - BEST` | `+0.0000` `[+0.0000, +0.0000]` | `+0.0000` `[+0.0000, +0.0000]` | `+0.0000` `[+0.0000, +0.0000]` |
| `SEP-HEAD - FROZEN-SHARED` | `+0.0000` `[-0.0075, +0.0075]` | `-0.0075` `[-0.0500, +0.0275]` | `+0.0035` `[+0.0000, +0.0104]` |
| `SEP-HEAD - FREE` | `+0.9850` `[+0.9800, +0.9925]` | `+0.8150` `[+0.7950, +0.8325]` | `+0.0660` `[+0.0417, +0.0937]` |
| `SEP-HEAD - CAPACITY-CTRL` | `+0.9775` `[+0.9675, +0.9875]` | `+0.8100` `[+0.7875, +0.8275]` | `+0.0208` `[+0.0035, +0.0451]` |
| `FROZEN-SHARED - BEST` | `+0.0000` `[-0.0075, +0.0075]` | `+0.0075` `[-0.0275, +0.0500]` | `-0.0035` `[-0.0104, +0.0000]` |
| `FROZEN-SHARED - FREE` | `+0.9850` `[+0.9800, +0.9925]` | `+0.8225` `[+0.7775, +0.8725]` | `+0.0625` `[+0.0382, +0.0903]` |
| `CAPACITY-CTRL - FREE` | `+0.0075` `[+0.0025, +0.0150]` | `+0.0050` `[-0.0050, +0.0150]` | `+0.0451` `[+0.0174, +0.0799]` |
| `FREE - BEST` | `-0.9850` `[-0.9925, -0.9800]` | `-0.8150` `[-0.8325, -0.7950]` | `-0.0660` `[-0.0937, -0.0417]` |

---

## 3. Bob Profile (8-Test Home Battery) — 250k

Per-test score = first present of `success`, `survived`, `ratio`, `tracks`, else `lifespan / 3000`.

### 3.1 Per-Test & Overall Means

| Arm | Overall [95% CI] | `L2` | `R2` | `R5d` | `M2` | `M2e` | `G2` | `A2` | `A5s` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BEST` | `0.8654` `[0.8558, 0.8747]` | `0.9806` | `1.0000` | `0.6875` | `1.0000` | `0.4450` | `0.9929` | `1.0000` | `0.8175` |
| `FREE` | `0.5748` `[0.5575, 0.5912]` | `0.0997` | `0.9340` | `0.5312` | `1.0000` | `0.1200` | `0.9291` | `0.9821` | `0.0025` |
| `CAPACITY-CTRL` | `0.5976` `[0.5802, 0.6120]` | `0.1440` | `0.9757` | `0.6094` | `1.0000` | `0.1350` | `0.9180` | `0.9911` | `0.0075` |
| `SEP-HEAD` | `0.8654` `[0.8558, 0.8747]` | `0.9806` | `1.0000` | `0.6875` | `1.0000` | `0.4450` | `0.9929` | `1.0000` | `0.8175` |
| `FROZEN-SHARED` | `0.8660` `[0.8561, 0.8744]` | `0.9773` | `1.0000` | `0.6719` | `1.0000` | `0.4600` | `0.9936` | `1.0000` | `0.8250` |

### 3.2 Bob Profile Overall Contrasts

| Contrast | Δ [95% CI] |
|---|---:|
| `SEP-HEAD - BEST` | `+0.0000` `[+0.0000, +0.0000]` |
| `SEP-HEAD - FROZEN-SHARED` | `-0.0005` `[-0.0071, +0.0071]` |
| `SEP-HEAD - FREE` | `+0.2906` `[+0.2710, +0.3122]` |
| `SEP-HEAD - CAPACITY-CTRL` | `+0.2679` `[+0.2464, +0.2929]` |
| `FROZEN-SHARED - BEST` | `+0.0005` `[-0.0071, +0.0071]` |
| `FROZEN-SHARED - FREE` | `+0.2911` `[+0.2726, +0.3110]` |
| `CAPACITY-CTRL - FREE` | `+0.0227` `[+0.0114, +0.0371]` |
| `FREE - BEST` | `-0.2906` `[-0.3122, -0.2710]` |

---

## 4. Crafter Scores & Decomposed Metrics (Pooled 8 × 200 = 1,600 Lives)

### 4.1 Scores & Decomposed Metrics Across Checkpoints

(`collect_sapling`, `eat_plant`, and `place_plant` are `0.00%` across all arms and checkpoints.)

| Arm | Ckpt | 8-Score | 22-Score | `sleep` | `steps` | `cells` | `collect_drink` | `collect_wood` | `eat_cow` | `defeat_zombie` | `wake_up` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `BEST` | `0k` | `8.97%` | `1.50%` | `0.0811` | `179.2` | `59.9` | `87.38%` | `85.88%` | `13.00%` | `17.12%` | `49.12%` |
| `FREE` | `50k` | `8.60%` | `1.46%` | `0.2209` | `182.8` | `51.0` | `77.75%` | `79.00%` | `13.25%` | `11.88%` | `61.25%` |
| `FREE` | `150k` | `5.81%` | `1.03%` | `0.7431` | `167.1` | `13.0` | `27.75%` | `38.75%` | `4.06%` | `7.56%` | `92.75%` |
| `FREE` | `250k` | `4.80%` | `0.92%` | `0.7894` | `166.0` | `9.5` | `16.88%` | `23.31%` | `2.94%` | `6.69%` | `95.69%` |
| `CAPACITY-CTRL` | `50k` | `9.17%` | `1.50%` | `0.1790` | `181.3` | `56.0` | `80.00%` | `85.69%` | `13.88%` | `15.88%` | `64.06%` |
| `CAPACITY-CTRL` | `150k` | `7.33%` | `1.26%` | `0.5482` | `169.6` | `22.9` | `42.44%` | `57.06%` | `6.06%` | `13.50%` | `88.94%` |
| `CAPACITY-CTRL` | `250k` | `7.09%` | `1.18%` | `0.5920` | `173.5` | `16.9` | `30.00%` | `45.94%` | `7.00%` | `15.56%` | `94.31%` |
| `SEP-HEAD` | `50k` | `8.97%` | `1.50%` | `0.0821` | `183.4` | `59.6` | `88.44%` | `85.75%` | `13.19%` | `16.75%` | `48.88%` |
| `SEP-HEAD` | `150k` | `8.88%` | `1.48%` | `0.0884` | `180.5` | `60.4` | `86.75%` | `85.31%` | `12.75%` | `15.69%` | `51.25%` |
| `SEP-HEAD` | `250k` | `8.93%` | `1.51%` | `0.0911` | `181.3` | `60.4` | `87.06%` | `86.00%` | `12.62%` | `15.00%` | `55.56%` |

### 4.2 Crafter Contrasts (Two-Level Paired Bootstrap, 2,000 Resamples, `default_rng(0)`)

| Contrast | 8-Score Δ (pp) [95% CI] | 22-Score Δ (pp) [95% CI] |
|---|---:|---:|
| `SEP-HEAD(250k) - BEST(0k)` | `-0.041` `[-0.400, +0.325]` | `+0.002` `[-0.049, +0.051]` |
| `SEP-HEAD(250k) - FREE(250k)` | `+4.134` `[+2.967, +5.609]` | `+0.587` `[+0.445, +0.800]` |
| `SEP-HEAD(250k) - CAPACITY-CTRL(250k)` | `+1.838` `[+0.935, +2.859]` | `+0.323` `[+0.228, +0.444]` |
| `CAPACITY-CTRL(250k) - BEST(0k)` | `-1.879` `[-2.902, -0.963]` | `-0.321` `[-0.438, -0.228]` |
| `CAPACITY-CTRL(250k) - FREE(250k)` | `+2.296` `[+1.363, +3.366]` | `+0.265` `[+0.148, +0.414]` |
| `FREE(250k) - BEST(0k)` | `-4.175` `[-5.684, -2.942]` | `-0.585` `[-0.799, -0.430]` |
| `SEP-HEAD(150k) - BEST(0k)` | `-0.090` `[-0.450, +0.266]` | `-0.021` `[-0.069, +0.026]` |
| `SEP-HEAD(150k) - FREE(150k)` | `+3.067` `[+2.287, +4.030]` | `+0.458` `[+0.370, +0.571]` |
| `SEP-HEAD(150k) - CAPACITY-CTRL(150k)` | `+1.548` `[+0.744, +2.624]` | `+0.226` `[+0.118, +0.359]` |
| `SEP-HEAD(50k) - BEST(0k)` | `-0.003` `[-0.428, +0.420]` | `-0.005` `[-0.059, +0.049]` |
| `SEP-HEAD(50k) - FREE(50k)` | `+0.371` `[-0.591, +1.552]` | `+0.038` `[-0.080, +0.188]` |
| `SEP-HEAD(50k) - CAPACITY-CTRL(50k)` | `-0.205` `[-0.857, +0.432]` | `-0.003` `[-0.079, +0.071]` |

---

## 5. Training Log Summary (Mean Across 8 Seeds)

| Arm | Lives | Updates @250k | Drift @50k | Drift @150k | Drift @250k | Seconds @250k |
|---|---:|---:|---:|---:|---:|---:|
| `FREE` | `1433.0` | `4502.0` | `0.3083` | `0.7058` | `0.9627` | `5266.3` |
| `CAPACITY-CTRL` | `1406.5` | `4450.5` | `0.2091` | `0.5770` | `0.8581` | `5214.0` |
| `SEP-HEAD` | `1358.9` | `4345.6` | `0.1474` | `0.3301` | `0.4653` | `4674.7` |

---

## 6. Pre-Registered Verdicts

- **`learned_new_skill`:** **FALSE** — `SEP-HEAD(250k) - BEST(0k)` reachable 8-score lower 95% CI is `-0.400` pp (criterion requires `> 0`).
- **`collapse_prevented`:** **TRUE** — `SEP-HEAD(250k) - FREE(250k)` reachable 8-score lower 95% CI is `+2.967` pp (`> 0`) AND `SEP-HEAD(250k) - BEST(0k)` lower 95% CI is `-0.400` pp (`>= -0.50` pp).
- **Home retention (`BARE` & `Bob Profile`):** **PASS** — `SEP-HEAD` matches `BEST` identically (`0.0000` delta across `home`, `A5s`, `R2`, and `Bob Profile`), and beats `FREE` (`+0.9850 [+0.9800, +0.9925]` on `home`). Notably, `FROZEN-SHARED` (using the adapted Crafter head at home) also preserves home skills (`home = 0.9900`, `Bob Profile = 0.8660`, `0.0005 [-0.0071, +0.0071]` vs `BEST`), showing that freezing the shared planner—rather than head routing alone—prevented catastrophic forgetting in Mind Lab while preventing sleep collapse in Crafter, though without learning new Crafter skills beyond `BEST 0k`.
