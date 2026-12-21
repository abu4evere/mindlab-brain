# EXPLORATORY Read-only Follow-up on Saved Part B Data (`REAL` vs `REAL-ZEROED`)

**STATUS: EXPLORATORY (read-only on [`partB_all.json`](file:///D:/mindlab/portable/output/curiosity_v1_1_partB/partB_all.json) via [`followup_exploratory.py`](file:///D:/mindlab/portable/studies/curiosity_partB/followup_exploratory.py)).**
Frozen Part A (`A4`/`A5` fails) and Part B (`Exploration: Improves | Safety: Safety not established`) verdicts stand completely unchanged. No new runs or code changes were made.

---

## 1. Coverage Timing (all 80 lives in denominator)
**What the saved data cannot answer:** `partB_all.json` stores only life-end `steps` and life-end `buttons_tried`, not per-step action traces or the first step each button was pressed. Exact coverage shares at step cutoffs `500`, `1,000`, and `1,500` across surviving lives therefore cannot be read from saved data.

**What the saved data does show directly:**
- **Early-death coverage gap (`steps <= 500`, all 80 lives in denominator):**
  - `REAL`: **`0/80` (`0.0000`)** lives died by step 500 with `< 5` buttons tried (`11/80 = 0.1375` died by step 500 already having tried all 5).
  - `REAL-ZEROED`: **`11/80` (`0.1375`)** lives died by step 500 with `< 5` buttons tried (`6/80 = 0.0750` died by step 500 with all 5).
  - Paired 16-seed difference in `died <= 500 with < 5 buttons`: **`-0.1375`** (95% CI **`[-0.2250, -0.0625]`**).
  - No additional lives in either arm died with `< 5` buttons between step 501 and step 1,500 (same `0.0000` vs `0.1375` at `<= 1,000` and `<= 1,500`).
- **Short lives (`< 3,000` steps) vs full lives (`3,000` steps):**
  - Short lives: `REAL` **`18/18` (`100%`)** tried all 5 buttons before dying, vs `REAL-ZEROED` **`11/22` (`50%`)**.
  - Full 3,000-step lives: `REAL` `59/62` (`95.2%`) vs `REAL-ZEROED` `57/58` (`98.3%`).
- **Takeaway:** Almost the entire `+11.25` pp coverage advantage in `REAL` comes from early-dying lives (`<= 490` steps), where curiosity-on Bob still tried all 5 buttons before dying rather than getting stuck on `< 5` buttons.

---

## 2. Feeder Use, Meal Conversion & 5-Role Allocation (paired 16 seeds)
Because `REAL` and `REAL-ZEROED` share the exact same land seed (`s * 100003 + k`) per life, `ButtonWorld.roles` is identical for each paired `(seed, life)`.

**What the saved data cannot answer:** `enabling_lamp` availability per step is **not** logged in `partB_all.json` (`enabling_lamp_on` was recorded only on 100-step probe snapshots in `REAL` = `0.4003`, and not recorded in `REAL-ZEROED`). We therefore cannot measure feeder-visit rate *given the feeder was available* (`enabling_lamp == 1`).

**What the saved data does show (paired `REAL - REAL-ZEROED`, 16 seeds):**

| Metric | REAL | REAL-ZEROED | Diff (`95% CI`) |
|---|---|---|---|
| `feeder_visits / life` | `636.38` | `634.63` | `+1.75` `[-131.75, +141.35]` |
| `enabling_switch_visits / life` | `555.48` | `620.98` | `-65.50` `[-172.46, +33.38]` |
| `meals / life` | `149.68` | `171.33` | `-21.65` `[-56.68, +14.68]` |
| `feeder_visits / step` | `0.2511` | `0.2744` | `-0.0233` `[-0.0667, +0.0208]` |
| `enabling_switch_visits / step` | `0.2251` | `0.2779` | **`-0.0528`** `[-0.0938, -0.0129]` |
| `meals / step` | `0.0577` | `0.0730` | **`-0.0154`** `[-0.0280, -0.0025]` |
| `meals / feeder_visit` (conversion) | `0.2330` | `0.2646` | `-0.0316` `[-0.0703, +0.0047]` |
| `share_other_switch` | `0.1962` | `0.1724` | `+0.0237` `[-0.0200, +0.0639]` |
| `share_noise` | `0.0738` | `0.0727` | `+0.0011` `[-0.0219, +0.0241]` |
| `share_nothing` | `0.2538` | `0.2025` | **`+0.0513`** `[+0.0073, +0.0963]` |

**Matched equal-time subset (`49/80` lives where BOTH arms survived 3,000 steps, `15/16` seeds, `114` excluded):**
- `meals / life`: `173.93` vs `229.32` (`-55.39` `[-98.32, -13.24]`)
- `feeder_visits / life`: `695.06` vs `905.62` (`-210.56` `[-391.46, -35.09]`)
- `enabling_switch_visits / life`: `730.05` vs `876.79` (`-146.73` `[-287.25, -20.14]`)
- `meals / feeder_visit`: `0.2606` vs `0.2601` (`+0.0005` `[-0.0498, +0.0628]`)
- `felt_mean`: `0.0263` vs `0.0260` (`+0.0002` `[-0.0080, +0.0086]`)

**Takeaway:** On surviving 3,000-step lives, `REAL` took fewer feeder and enabling-switch visits (spending `+5.13%` more steps on `nothing`), yet kept **identical meal-per-feeder conversion (`0.2606` vs `0.2601`) and identical felt badness (`0.0263` vs `0.0260`)**.

---

## 3. Summary of What Saved Logs Cannot Answer
1. **Intermediate coverage timing (`500`, `1,000`, `1,500` steps) on surviving lives** (requires logging first-visit step per button).
2. **Feeder use conditioned on `enabling_lamp == 1`** (requires logging per-step `enabling_lamp` state in both arms).
