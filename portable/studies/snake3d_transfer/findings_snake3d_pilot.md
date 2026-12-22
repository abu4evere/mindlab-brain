# Findings: 3D Snake Transfer Pilot (`2D -> 3D`)

**Frozen Protocol:** [study_snake3d_transfer_pilot_frozen.md](file:///D:/mindlab-snake3d/design/portable_brain/study_snake3d_transfer_pilot_frozen.md) (`snake3d-transfer-pilot-frozen`)  
**Branch / Base:** `pilot/snake-3d-transfer` from `master` `4d0ae5b7` (`master` untouched).  
**Sample:** `16` paired seeds `500..515` (`80` 2D pretraining lives/seed; `40` 3D lives/board/arm = `640` lives/arm per board type).  
**Board validation:** `0` shortest-legal-move mismatches across all `640` paired initial boards.  
**2D Pretraining (`L51–80`):** mean `5.59` apples/life (SD `2.86`, min `2.33`, max `11.67`).

---

## 1. Primary Metric (`initial_apple_reached` — Fraction of Lives Reaching Either Initial Apple)

| Board Type | `2D-trained` | `Fresh` | Paired Gain (`2D-TR - FRESH`) | 95% Bootstrap CI | Verdict |
|---|---:|---:|---:|---:|---|
| **`cross_layer`** (requires layer change) | `179/640` (`0.2797`) | `172/640` (`0.2687`) | `+0.0109` (`+1.09 pp`) | `[-0.0422, +0.0625]` | **INCONCLUSIVE** |
| **`same_layer`** (distance-matched control) | `233/640` (`0.3641`) | `182/640` (`0.2844`) | `+0.0797` (`+7.97 pp`) | `[-0.0234, +0.1875]` | **INCONCLUSIVE** |
| **Interaction (`cross_gain - same_gain`)** | — | — | `-0.0687` (`-6.87 pp`) | `[-0.1719, +0.0266]` | **INCONCLUSIVE** |

---

## 2. Secondary Metrics (Reported Separately)

### `cross_layer` (`640` lives/arm)
- **Censored `time_to_first_apple` (cap `600`):** `2D-trained` `445.76` vs `fresh` `450.82`, gain `-5.05` `[-34.64, +23.98]` (conditional median among reached: `34.0` vs `34.0`)
- **`apples_eaten / life`:** `0.3688` vs `0.3484`, gain `+0.0203` `[-0.0672, +0.1141]`
- **`steps / life`:** `78.63` vs `80.70`, gain `-2.08` `[-15.85, +11.21]`
- **Deaths (`640`):** `2D-trained` = `425` wall, `145` self, `70` starved | `fresh` = `442` wall, `118` self, `80` starved

### `same_layer` (`640` lives/arm)
- **Censored `time_to_first_apple` (cap `600`):** `2D-trained` `392.04` vs `fresh` `438.24`, gain `-46.21` `[-107.07, +11.10]` (conditional median among reached: `17.0` vs `19.0`)
- **`apples_eaten / life`:** `0.7703` vs `0.4875`, gain `+0.2828` `[-0.0453, +0.7063]`
- **`steps / life`:** `74.80` vs `76.90`, gain `-2.10` `[-14.22, +8.96]`
- **Deaths (`640`):** `2D-trained` = `443` wall, `158` self, `39` starved | `fresh` = `440` wall, `134` self, `66` starved

---

## 3. Interpretation
- With `16` paired seeds, all three primary intervals span `0` and are **inconclusive** under the frozen rules.
- Directionally, `2D-trained` Bob showed a larger point-estimate lift on `same_layer` boards (`+7.97 pp` reach rate, `0.77` vs `0.49` apples/life) than on `cross_layer` boards (`+1.09 pp`), giving an interaction point estimate of `-6.87 pp` `[-17.19, +2.66] pp`. That points toward any 2D carryover helping **general horizontal Snake skill** rather than height navigation — and both arms still hit walls/ceilings/floors frequently (`~425–443` wall deaths out of `640` lives) over the `40`-life 3D budget.
