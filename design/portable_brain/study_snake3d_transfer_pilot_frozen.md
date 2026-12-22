# Frozen Study Protocol: 3D Snake Transfer Pilot (`2D -> 3D`)

**Status:** FROZEN BEFORE DATA (`snake3d-transfer-pilot-frozen`)  
**Date:** 2026-12-21  
**Branch / Base:** `pilot/snake-3d-transfer` built from merged `master` `4d0ae5b7` (Candidate B). `master` remains untouched.

---

## 1. Research Question
Does living in 2D `SnakeWorld` first help Bob learn to survive and reach apples in 3D `Snake3DWorld`?

---

## 2. Experimental Design
- **Seeds:** `16` paired seeds **`500..515`**.
- **2D Pretraining (`SnakeWorld`):** For each seed `s`, train one `Agent` (`6,777` shared + `6,372` 2D body = `13,149` params) for **`80` lives** (`life = 600`, `size = 10`, `n_apples = 2`, life seeds `s * 100 + k`).
- **3D Transfer Pairing (`make_paired_3d_agents`):**
  - **`2D-trained` arm:** carries over **ONLY** the `6,777` learned shared core weights (`encoder.gru`, `model`, `value`; `slow["gru"]` reset to match `encoder.gru`).
  - **`Fresh` arm:** starts with untrained shared core weights.
  - **Cleared & matched in both arms:** empty `Replay`, zeroed recurrent state (`h`, `h_slow`, `z`), `prev_action = None`, `prev_needs = None`, fresh optimizers (`t = 0`), bit-for-bit identically initialized 3D body interfaces (`body_init_seed = s * 10 + 1`; `6,777` shared + `7,260` 3D body = `14,037` total), and identical 3D runtime RNG (`run_seed = s * 10 + 2`).
- **3D Evaluation (`Snake3DWorld`, `10×10×3`, `n_apples = 2`, `life = 600`):**
  - **`cross_layer` boards:** every apple spawns on `z != head_z` (on reset `z in {0, 2}`), so reaching either initial apple **requires** changing layers.
  - **`same_layer` boards (distance-matched control):** every apple spawns on `z == head_z` (on reset `z == 1`), matched on **exact shortest legal move count** accounting for starting heading and 3-segment starting body.
  - Each board type runs **`40` lives** (`life = 600`, life seeds `s * 1000 + k`) independently from a fresh copy of the pre-3D paired checkpoint.
  - **Board validation:** assert `0` shortest-legal-move mismatches across all `16 × 40 = 640` paired initial boards before analysis.

---

## 3. Primary Metric, Secondary Metrics & Pass Criteria (Frozen Before Data)
- **Primary metric (identical on both board types):**
  - `initial_apple_reached` = fraction of lives where Bob eats either of the two initial apples before death or step `600` (`first_apple_step is not None`).
- **Secondary metrics (reported separately; never substitute for primary):**
  - `time_to_first_apple` (censored at `600` for deaths/timeouts, plus conditional median among reached lives)
  - `apples_eaten` (mean total apples per life)
  - `steps` (mean survival steps per life, plus `wall` / `self` / `starved` / `survived` death counts)
- **Paired comparisons (`10,000`-draw 95% percentile bootstrap over `16` seeds, `np.random.default_rng(0)`):**
  - `gain_cross = trained_cross - fresh_cross`
  - `gain_same = trained_same - fresh_same`
  - `interaction = gain_cross - gain_same` (paired across the same seed `s`)
- **Interpretation rules:**
  - `gain_cross` 95% CI `> 0`: evidence of transfer to a task that requires height.
  - `interaction` (`gain_cross - gain_same`) 95% CI `> 0`: evidence that the transfer benefit goes beyond general Snake skill.
  - Any 95% CI spanning `0`: report **`INCONCLUSIVE`** (not failure).
  - Any 95% CI `< 0`: evidence of negative transfer / interference.
