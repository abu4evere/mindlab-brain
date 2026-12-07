# V2-11 findings: learning Crafter with a separate action head ("room") (7 Dec 2026)

**Status: final, 7 Dec 2026. The blind recompute matches** (`recompute_v211_blind.md`: a fresh session that never saw `analyse_v211.py` or `output/analysis.*`; every number identical to the third decimal, the same verdicts: `learned_new_skill=False`, `collapse_prevented=True`, home retention pass). Plan: `questions.md` (`V211-frozen`, the creator's "yes" of 6 Dec). Numbers: `output/analysis.md` (`analyse_v211.py`, committed before data). Runs: Oracle (seeds 1–4) and Google (seeds 5–8), both Linux; 32 jobs, 0 failures; 80 Crafter evals of 200 lives, 40 Mind Lab batteries, 320 Bob Profile results.

## In one line
Freezing `MoveVIN`'s 228-parameter shared planner with a Crafter-specific linear residual actor and critic (`SEP-HEAD`) **prevented both home forgetting (`0.990` vs `BEST 0.990`) and the Crafter sleep collapse (`8.93%`, sleep `0.091` vs `FREE 4.80%`, sleep `0.789`)**, but **did not learn new Crafter skills beyond `BEST 0k` (`8.97%`)**; meanwhile, adding the same extra head weights without freezing the planner (`CAPACITY-CTRL`) still collapsed in Crafter (`7.09%`, sleep `0.592`) and lost home (`0.013`).

## 1. Crafter (new world): collapse prevented, no new skill learned
Reachable score (8 achievements) and 22-score, frozen evals of 200 held-out lives per seed (pooled 1,600 lives per cell; `BEST 0k`: reachable `8.97%`, 22-score `1.50%`):

| arm | 50k | 150k | 250k | 250k − BEST 0k | 250k − FREE |
|---|---|---|---|---|---|
| `FREE` | 8.60% (1.46%) | 5.81% (1.03%) | 4.80% (0.92%) | −4.175 [−5.684, −2.942] | — |
| `CAPACITY-CTRL` | 9.17% (1.50%) | 7.33% (1.26%) | 7.09% (1.18%) | −1.879 [−2.902, −0.963] | +2.296 [+1.363, +3.366] |
| `SEP-HEAD` | 8.97% (1.50%) | 8.88% (1.48%) | **8.93%** (1.51%) | **−0.041 [−0.400, +0.325]** | **+4.134 [+2.967, +5.609]** |

- `SEP-HEAD − CAPACITY-CTRL` at 250k: **+1.838 [+0.935, +2.859]** (reachable), **+0.323 [+0.228, +0.444]** (22-score).
- **Pre-registered verdict:**
  - `learned_new_skill`: **FALSE** (`SEP-HEAD − BEST 0k` lower 95% CI = `−0.400 ≤ 0`).
  - `collapse_prevented`: **TRUE** (`SEP-HEAD − FREE` lower 95% CI = `+2.967 > 0` and `SEP-HEAD − BEST 0k` lower 95% CI = `−0.400 ≥ −0.50`).

Decomposed Crafter behaviour at 250k (mean over 1,600 lives; `collect_sapling`, `eat_plant`, `place_plant` = `0.00%` everywhere):

| arm | sleep | steps | cells | `collect_drink` | `collect_wood` | `eat_cow` | `defeat_zombie` | `wake_up` |
|---|---|---|---|---|---|---|---|---|
| `BEST 0k` | 0.081 | 179.2 | 59.9 | 87.4% | 85.9% | 13.0% | 17.1% | 49.1% |
| `FREE 250k` | 0.789 | 166.0 | 9.5 | 16.9% | 23.3% | 2.9% | 6.7% | 95.7% |
| `CAPACITY-CTRL 250k` | 0.592 | 173.5 | 16.9 | 30.0% | 45.9% | 7.0% | 15.6% | 94.3% |
| `SEP-HEAD 250k` | **0.091** | 181.3 | 60.4 | 87.1% | 86.0% | 12.6% | 15.0% | 55.6% |

## 2. Home world (Mind Lab at 250k): freezing the planner protects home even through the Crafter head
`SEP-HEAD` (evaluated with original frozen home head) and `FROZEN-SHARED` (same `SEP-HEAD` 250k checkpoint evaluated with the adapted Crafter head):

| brain (8 seeds) | home (`BARE.body`) | `A5s` (`BARE.planner`) | `R2` | Bob Profile |
|---|---|---|---|---|
| `BEST` | 0.990 | 0.818 | 1.000 | 0.865 |
| `FREE` | 0.005 | 0.003 | 0.934 | 0.575 |
| `CAPACITY-CTRL` | 0.013 | 0.007 | 0.979 | 0.598 |
| `SEP-HEAD` | **0.990** | **0.818** | **1.000** | **0.865** |
| `FROZEN-SHARED` | **0.990** | **0.825** | **0.997** | **0.866** |

- `SEP-HEAD − BEST`: `+0.000 [+0.000, +0.000]` across `home`, `A5s`, `R2`, and `Bob Profile` (original home path intact).
- `SEP-HEAD − FREE` (home): **+0.985 [+0.980, +0.992]**.
- `SEP-HEAD − CAPACITY-CTRL` (home): **+0.978 [+0.968, +0.988]**.
- `SEP-HEAD − FROZEN-SHARED` (home): **+0.000 [−0.008, +0.008]** (`Bob Profile`: `−0.0005 [−0.0071, +0.0071]`).

## What it means for Bob
- **Freezing the planner is the active protection, not head separation alone:** `FROZEN-SHARED` (using the adapted Crafter head at home) still scored `0.990` at home and `0.866` on the Bob Profile. The 250k Crafter head adaptation did not corrupt home behaviour; leaving the 228-param planner unfrozen (`FREE`, `CAPACITY-CTRL`) is what caused both home forgetting and the Crafter sleep collapse.
- **Extra weights without freezing (`CAPACITY-CTRL`) still fail:** Having the exact same expanded head without freezing the planner only slowed the collapse (`7.09%`, sleep `0.592`, home `0.013`).
- **Why Bob stays at ~9% in Crafter:** Under the `cx2.LearnPlayer` 5-move hand (`N, S, E, W, stay/sleep`), 5-channel eyes (`wall, unseen, food, shelter, staleness`), and drive-only reward, `BEST` 0k (`8.97%`) is already near the interface ceiling. A frozen planner + 5-move linear residual head prevents collapse but cannot unlock new Crafter skills.

## Limits
One new world (`Crafter` via `cx2` 5-move bridge); 8 seeds; Crafter 1.8.3 non-repeatability across runs/machines; `analyse_v211.py` listed `defeat_cow` in `DECOMP_ACH` whereas Crafter JSONLs record `eat_cow` (captured in `recompute_v211_blind.md`: `12.6%` for `SEP-HEAD` vs `13.0%` for `BEST 0k`); `G2` ratio in Bob Profile remains uncapped per existing convention.
