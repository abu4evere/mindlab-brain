# Curiosity v1.1 Part B Logged Baseline Diagnostics (Exploratory)

**Status:** Exploratory diagnostic rerun of the **unchanged** Curiosity v1.1 baseline (`6,777` shared + `3,756` body-specific = `10,533` parameters; seeds `100..115`, `5` lives per seed = `80` lives per arm).
**Frozen Verdicts Unchanged:**
- Frozen Part A (`REAL` vs `SHAM`) and frozen Part B (`Exploration: Improves (+0.1125 [+0.0250, +0.2000]) | Safety: Safety not established (crosses margin)`) remain untouched.
- Read-only logging (`record_behavior_logs=True`) was verified bit-for-bit invariant: `22 passed` in `portable/tests/test_checks.py` and **`BIT_EXACT_MATCH: 160/160 lives`** against `portable/output/curiosity_v1_1_partB/partB_all.json`.

---

## 1. Coverage Timing (All 80 Lives in Denominator)

Lives that died before trying all 5 buttons (`step_all_buttons_tried is None`) are counted as **not covered**.

| Step cutoff | REAL (n/80, rate) | REAL-ZEROED (n/80, rate) | Paired diff (REAL - ZEROED) | 95% Bootstrap CI |
|---:|---:|---:|---:|---:|
| 50 | 40/80 (0.5000) | 28/80 (0.3500) | +0.1500 | [+0.0125, +0.3000] |
| 100 | 48/80 (0.6000) | 36/80 (0.4500) | +0.1500 | [+0.0125, +0.2875] |
| 210 | 68/80 (0.8500) | 50/80 (0.6250) | +0.2250 | [+0.0875, +0.3625] |
| 500 | 73/80 (0.9125) | 57/80 (0.7125) | +0.2000 | [+0.0750, +0.3250] |
| 1000 | 76/80 (0.9500) | 64/80 (0.8000) | +0.1500 | [+0.0625, +0.2375] |
| 1500 | 76/80 (0.9500) | 67/80 (0.8375) | +0.1125 | [+0.0250, +0.2000] |
| 3000 | 77/80 (0.9625) | 68/80 (0.8500) | +0.1125 | [+0.0250, +0.2125] |

**Descriptive conditional timing (among lives that reached 5/5):**
- `REAL`: `n = 77/80`, mean `123.23`, median `45.0`, IQR `[20.0, 136.0]`, min `6`, max `1874`.
- `REAL-ZEROED`: `n = 68/80`, mean `244.54`, median `75.5`, IQR `[34.8, 218.2]`, min `6`, max `1775`.

**Conclusion on exploration timing:** REAL's coverage advantage appears **very early** — already `+15.0 pp` by step `50` and peaking at `+22.5 pp` by step `210` — showing Bob explores all 5 buttons faster early in life, rather than only surviving longer.

---

## 2. Opportunity-Adjusted Feeder Use & Meal Conversion (All 80 Lives)

Computed across all `80` lives per arm with **no survival selection bias**.

**Pooled counts (all 80 lives):**
- `steps_total`: REAL `201,607` vs ZEROED `183,503`
- `steps_feeder_available`: REAL `79,790` vs ZEROED `72,907`
- `steps_feeder_available_and_hungry`: REAL `79,790` vs ZEROED `72,907`
- `feeder_visits_total`: REAL `50,910` vs ZEROED `50,770`
- `feeder_visits_when_available`: REAL `11,974` vs ZEROED `13,706`
- `feeder_visits_when_unavailable`: REAL `38,936` vs ZEROED `37,064`
- `feeder_available_at_zero_hunger_visits`: REAL `0` vs ZEROED `0`
- `meals_earned` (`= meals_earned_when_available`): REAL `11,974` vs ZEROED `13,706`

**16-seed paired comparisons (`REAL - REAL-ZEROED`):**
- **Feeder availability (`avail_frac`):** REAL `0.3965` (pool `0.3958`) vs ZEROED `0.3975` (pool `0.3973`), diff `-0.0010` `[-0.0348, +0.0326]`. Both arms had the feeder enabled ~40% of steps.
- **Visits per available step (`visits_per_avail_step`):** REAL `0.1487` (pool `0.1501`) vs ZEROED `0.1851` (pool `0.1880`), diff `-0.0364` `[-0.0731, +0.0023]`.
- **Meals per available step (`meals_per_avail_step`):** REAL `0.1487` vs ZEROED `0.1851`, diff `-0.0364` `[-0.0734, +0.0038]`.
- **Conversion when available (`conv_when_avail`):** REAL `1.0000` vs ZEROED `1.0000`, diff `+0.0000` `[+0.0000, +0.0000]`. Every single visit to an enabled feeder converted into a meal (`0` zero-hunger visits).
- **Visits per unavailable step (`visits_per_unavail_step`):** REAL `0.3176` vs ZEROED `0.3329`, diff `-0.0153` `[-0.0642, +0.0376]`.

**Conclusion on meals:** Bob did **not** lose meals from worse conversion or from keeping the enabling lamp off (`avail_frac` was identical, and conversion when available was `100%` in both arms). Instead, REAL visited the feeder ~`19.7%` less often per available step (`0.1487` vs `0.1851`, CI slightly crosses `0`), pointing to curiosity competing with feeder visits when hunger is mild.
