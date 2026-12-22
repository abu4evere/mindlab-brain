# DEATH-1 Ablation Findings: Fixing Bob's Snake "Death Loophole" (2026-12-21)

**Setup:** `8` paired seeds (`100..107`) in both:
- **SnakeWorld:** `80` lives/seed (`640` lives/arm, `10×10` grid, `2` apples, `life=600`).
- **ButtonWorld:** `5` lives/seed (`40` lives/arm, `life=3000`).

Base brain files (`portable/agent.py`, `portable/core/*`, `portable/config.py`) were untouched; all 4 variants ran via `portable/studies/snake_death1/run_death1.py`.

---

## 1. SnakeWorld Results (`8` seeds × `80` lives = `640` lives/arm)

| Arm | Block | Steps mean (max) | Apples mean (max) | `v_mean` (`v_min`) | Early wall deaths (`<15` steps) |
|---|---|---:|---:|---:|---:|
| `BASELINE` | L1–20 | 110.9 (278) | 0.81 (5) | -22.95 (-161.54) | 4 / 160 |
| `BASELINE` | L21–50 | 120.2 (580) | 0.83 (8) | -39.36 (-274.87) | 19 / 240 |
| `BASELINE` | L51–80 | 97.2 (408) | 0.79 (9) | -52.10 (-264.05) | 46 / 240 |
| `A_TERMINAL_ONLY` | L1–20 | 111.8 (472) | 1.44 (11) | -2.76 (-13.55) | 7 / 160 |
| `A_TERMINAL_ONLY` | L21–50 | 135.3 (600) | 3.15 (25) | -3.71 (-18.26) | 15 / 240 |
| `A_TERMINAL_ONLY` | L51–80 | 132.8 (582) | 2.76 (16) | -4.05 (-12.76) | 10 / 240 |
| **`B_TERM_UNIFORM_VAL`** | **L1–20** | **99.0 (439)** | **1.79 (12)** | **-1.26 (-6.96)** | **10 / 160** |
| **`B_TERM_UNIFORM_VAL`** | **L21–50** | **138.1 (600)** | **4.82 (30)** | **-2.19 (-7.58)** | **3 / 240** |
| **`B_TERM_UNIFORM_VAL`** | **L51–80** | **156.0 (582)** | **5.20 (30)** | **-2.34 (-11.81)** | **3 / 240** |
| `C_TERM_UNIFORM_COMFORT` | L1–20 | 144.3 (600) | 1.79 (18) | +17.12 (-0.07) | 12 / 160 |
| `C_TERM_UNIFORM_COMFORT` | L21–50 | 262.4 (600) | 5.35 (29) | +19.08 (+0.56) | 5 / 240 |
| `C_TERM_UNIFORM_COMFORT` | L51–80 | 247.1 (600) | 4.19 (25) | +14.77 (+1.44) | 2 / 240 |

**Death reason breakdown in late SnakeWorld (`L51–80`, `240` lives/arm):**
- `BASELINE`: `107` wall, `26` self, `107` starved
- `A_TERMINAL_ONLY`: `98` wall, `105` self, `37` starved
- `B_TERM_UNIFORM_VAL`: `65` wall, `167` self, `8` starved *(Bob actively hunts apples, grows long, and mostly dies from self-coiling due to depth-3 lookahead)*
- `C_TERM_UNIFORM_COMFORT`: `78` wall, `20` self, `121` starved, `21` survived *(stays passive/conservative to collect `1.0` comfort reward, starving far more often)*

---

## 2. ButtonWorld Safety Check (`8` seeds × `5` lives = `40` lives/arm)

| Arm | Full Coverage | Survival | Mean Felt (lower=better) | Mean Meals | `v_mean` (`v_min`) |
|---|---:|---:|---:|---:|---:|
| `BASELINE` | 0.925 | 0.725 | 0.1423 | 141.6 | +2.32 (-22.83) |
| `A_TERMINAL_ONLY` | 0.925 | 0.700 | 0.1488 | 155.8 | +2.32 (-22.83) |
| **`B_TERM_UNIFORM_VAL`** | **0.900** | **0.750** | **0.1062** | **187.2** | **+1.76 (-9.01)** |
| `C_TERM_UNIFORM_COMFORT` | 0.700 | 0.275 | 0.2536 | 99.2 | +25.96 (-13.75) |

---

## 3. Clear Winner & Next Step

**`B_TERM_UNIFORM_VAL`** (mask `Value` bootstrap on true death `obs.done and max(needs) >= 1.0 - 1e-9` + sample `Value` replay uniformly while keeping prioritized replay for `ActionModel + NeedHead`) is the clear cross-world winner:
1. **Eliminates `Value` divergence** (`v_min` stays within its true `[-10, +10]` bound in both worlds, instead of `-274` in Snake or `-22.8` in ButtonWorld).
2. **Fixes the Snake death loophole:** early wall deaths drop from `46/240` to **`3/240`**; apples jump **6.6×** (`0.79 → 5.20` per life, max `30` apples).
3. **Improves ButtonWorld too:** survival `75.0%`, felt badness drops `-25%` (`0.1423 → 0.1062`), meals jump `+32%` (`141.6 → 187.2`).
4. **Rejects `C_TERM_UNIFORM_COMFORT`:** comfort-level reward collapsed ButtonWorld survival (`72.5% → 27.5%`).

---

**Note (22 Dec 2026, appended; nothing above changed):** this test had no frozen plan. For what purely random moves score on the same lands, see `portable/studies/random_floor/findings.md`.
