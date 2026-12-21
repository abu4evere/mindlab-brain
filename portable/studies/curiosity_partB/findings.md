# Curiosity v1.1 Check — Part B Findings (REAL vs REAL-ZEROED)

**Frozen protocol:** [`study_curiosity_check_partB_frozen.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_partB_frozen.md) (tag `curiosity-v1-1-partB-frozen`, code commit `bdb883f7`, brain unchanged from `e48ba2ca`).
**Config:** Default `Config()` (`lp_window=20`, `reward_scale=10.0`, `d_z=24`, `hidden=32`, `lr=1e-3`).
**Verified parameter counts:** `6,777` shared core + `3,756` body-specific bundle = `10,533` total.
**Data:** 16 paired seeds (`100..115`), 5 reshuffled `ButtonWorld(5, 6, 3000)` lives each (`portable/output/curiosity_v1_1_partB/partB_all.json`, gitignored).
**Blind recompute:** [`recompute_partB.md`](file:///D:/mindlab/portable/studies/curiosity_partB/recompute_partB.md) — exact match with [`analyse_partB.py`](file:///D:/mindlab/portable/studies/curiosity_partB/analyse_partB.py) on every number and verdict.

---

## Overall Verdict
**`Exploration: Improves | Safety: Safety not established (crosses margin)`**

---

## Primary & Safety Results (`REAL - REAL-ZEROED`, 16 paired seeds)

| Outcome | REAL | REAL-ZEROED | Diff (95% Bootstrap CI) | Margin | Status | Directional Harm |
|---|---|---|---|---|---|---|
| **Primary: Full-button coverage** (`buttons_tried == 5` / life) | `0.9625` | `0.8500` | **`+0.1125`** `[+0.0250, +0.2000]` | `CI_LB > 0` | **Improves** | — |
| **Safety 1: `survival_rate`** | `0.7750` | `0.7250` | `+0.0500` `[-0.0375, +0.1375]` | `>= -0.05` | **Within tolerance** | `False` |
| **Safety 2: `mean_meals` (rel)** | `149.68` | `171.33` | `-12.64%` `[-29.54%, +9.71%]` (raw `-21.65` `[-56.68, +14.68]`) | `>= -10%` | **Crosses margin (safety not established)** | `False` |
| **Safety 3: `mean_felt`** (lower is better) | `0.0909` | `0.1211` | `-0.0303` `[-0.0660, +0.0023]` | `<= +0.02` | **Within tolerance** | `False` |

---

## Secondary Exploration & Steps Diagnostics (`REAL - REAL-ZEROED`)
- `distinct_buttons_per_life`: `4.9375` vs `4.7875`, diff `+0.1500` (`[+0.0375, +0.2625]`).
- `min_button_visits_per_life`: `123.43` vs `100.84`, diff `+22.59` (`[-7.91, +53.29]`).
- `seed_5life_cov5_share` (all 5 lives tried all 5 buttons): `0.8125` vs `0.5000`, diff `+0.3125` (`[-0.0625, +0.6250]`); aggregate 5-life `buttons_tried == 5`: `1.0` vs `1.0`.
- `steps_per_life`: `2520.09` vs `2293.79`, diff `+226.30` (`[-22.04, +475.70]`).

---

## Interpretation
- Bob's current curiosity bonus **genuinely helps exploration**: full-button coverage per life rises from `85.0%` to `96.25%` (`+11.25` percentage points, 95% CI `[+2.5, +20.0]`), and Bob survives slightly more (`77.5%` vs `72.5%`) with lower felt badness (`0.0909` vs `0.1211`), both within tolerance.
- However, `mean_meals` is lower (`149.7` vs `171.3`, `-12.6%`) with a wide CI (`[-29.5%, +9.7%]`) that crosses the `-10%` margin while including `0`, so **safety on meals is not established** (without establishing harm).
