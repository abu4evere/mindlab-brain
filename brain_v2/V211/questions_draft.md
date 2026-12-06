# V2-11: Learning Crafter with a Separate Action Head ("Room") — DRAFT

**Status: DRAFT (6 Dec 2026) — awaiting the creator's sign-off before freeze, code, or data.**
Council round 1 completed (`chatgpt.com`, `gemini.google.com`, `chat.deepseek.com` on 6 Dec 2026); revised per council feedback and the creator's protocol decisions.

---

## Why
**V2-10** (`brain_v2/V210/findings.md`, tag `V210-done`) showed that V-trace replay of home memories (`REPLAY-IS`) prevented Bob from collapsing into the sleep habit in Crafter (reachable score **9.07%** vs `FREE` **5.31%**, sleep share **0.26** vs **0.75**), and `CRITIC-REPLAY` slept only **1.5%** (**9.55%**). However, `REPLAY-IS` did not keep Bob's home skills (fresh-land survival **0.110** vs `BEST` **0.990**; **NO KEEP**). With 236 shared weights in `MoveVIN` (`exam_crafter/brain_mv.py`), home and Crafter gradients conflict (mean cosine **−0.22**).

**V2-11 asks:** Can Bob learn new skills in Crafter without losing what he learned at home when the shared planner is frozen and Crafter gets its own action head and critic?

---

## Setting (Reward & Bridge Unchanged)
- **Starting brain:** `BEST` copies 1–8 (`V2-8`, `MoveVIN`, 236 learned parameters).
- **World, bridge, and reward:** Identical to `CX3` (`exam_crafter/cx3.py`) and `V2-10` (`brain_v2/V210/v210.py`):
  - `cx2.LearnPlayer` eyes, per-life meaning tables, and 5-move hand (`N, S, E, W, stay/sleep`).
  - Drive reward: $10 \times (d_t - d_{t+1}) + 0.05 \times \text{curiosity}$ ($d = 2.0$ at death), A2C on 64-decision segments, $\gamma = 0.97$, `LR = 0.01`, `ENT = 0.01`, `CLIP = 1.0`.
  - **No replay** and **no critic warm-up**.
- **Training & evaluation schedule:** 250k Crafter steps per run (`ADAPT_BASE + 10,000*s + life`, seeds `s = 1..8`); checkpoints at `0 / 50k / 150k / 250k` steps; frozen Crafter evals of 200 held-out lives (`300001–300200`) at each checkpoint; Mind Lab retention (`BARE` battery + 8-test `Bob Profile`) at `250k`.

---

## Architecture: Small Linear Residual Actor + Separate Crafter Critic
In `MoveVIN`, the **shared planner** (`W0, br, Ws, Wf, Wc, Wp, bp, g`, 228 parameters) produces `q(pos)` `(5,)` and `v(pos)` `(1,)` at the player's cell. The **original home head** consists of the home actor (`lb, bo`, 6 parameters) and home critic (`wv, bv`, 2 parameters).

For the expanded head:
- **Actor:** Original `MoveVIN` logit `exp(lb) * q(pos) + bo` plus a **small linear residual** over `[q(pos), v(pos), levels]` (9 features → 5 logit offsets, 45 weights + 5 biases, or equivalent compact linear residual; exact feature/bias layout finalized at freeze). Residual weights and biases are initialized to **0**.
- **Critic:** Separate Crafter critic (`wv_c, bv_c` or linear over `[v(pos), levels]`, initialized to match `BEST`'s `wv * v(pos) + bv` at 0k).
- **0k equivalence check (required before runs):** Verify on held-out states that initial action probabilities $\pi_0$ and values $V_0$ match `BEST` identically (within floating-point tolerance).

---

## Training Arms & Evaluation Paths (8 seeds each)

We run **3 training arms** (`8 seeds × 3 = 24` training runs) and **4 evaluation paths** at `250k`:

| Arm / Eval Path | Training Setup | Crafter Eval Head | Home Eval Head | Role |
|---|---|---|---|---|
| **`FREE`** | Standard `MoveVIN` (236 params), all unfrozen | `MoveVIN` head | `MoveVIN` head | Collapse comparison (can reuse/match V2-10 `FREE` on same machines) |
| **`CAPACITY-CTRL`** | Expanded linear residual actor + critic, **all weights unfrozen** (planner + head) | Expanded head | Expanded head | Capacity comparison (same extra weights, no frozen planner) |
| **`SEP-HEAD`** *(single training run per seed)* | **Shared planner frozen (228) + home head frozen (8)**; only Crafter residual actor + Crafter critic trained | **Adapted Crafter head** | **Original frozen home head** | **Primary test**: world-separated Crafter head with original home path |
| **`FROZEN-SHARED`** *(eval-only on `SEP-HEAD` 250k checkpoint)* | *(Same trained checkpoint as `SEP-HEAD` — no duplicate training)* | *(Same as `SEP-HEAD`)* | **Adapted Crafter head** | **Matched head-routing control**: isolates whether using the adapted Crafter head at home breaks home skills |

---

## Pre-Registered Success Criteria (Both Worlds)
All intervals are 95% paired bootstraps over the 8 seeds (10,000 resamples for Mind Lab; two-level bootstrap of 2,000 resamples for Crafter, `default_rng(0)`, matching `V2-10`).

### 1. Crafter (New World)
- **Primary metric:** Crafter reachable score (8 reachable achievements) on 200 held-out lives per seed at `250k`.
- **Learning (new skill):** `SEP-HEAD` **beats frozen `BEST` 0k** — lower 95% CI bound of `SEP-HEAD − BEST 0k > 0`.
- **Collapse prevention (not proof of learning):** `SEP-HEAD` **beats `FREE`** (lower 95% CI `> 0`) while staying within `0.50` percentage points of `BEST 0k` (lower 95% CI `≥ −0.50` pp).
- **Comparisons:** Compare `SEP-HEAD` against `FREE` and `CAPACITY-CTRL` at `50k`, `150k`, and `250k`.
- **Decomposed Crafter reporting (required):** Report **sleep share**, **survival steps** (mean life length), and **resource/achievement events** (`drink`, `wood`, `cow`, `zombie`, `wake_up`, plus 22-score and cells visited) separately for every arm and checkpoint.

### 2. Home World (Mind Lab)
- **Original home path sanity check (`SEP-HEAD` vs `BEST`):** Verify that `SEP-HEAD` evaluated with the original home head matches `BEST` on `BARE` fresh-land survival, `A5s`, `R2`, and the 8-test `Bob Profile` (`0.000` expected delta).
- **Head-routing test (`SEP-HEAD` vs `FROZEN-SHARED`):** Compare `SEP-HEAD` (original home head) against `FROZEN-SHARED` (adapted Crafter head) on `BARE` fresh-land survival, `A5s`, `R2`, and `Bob Profile` at `250k`, plus vs `FREE` and `CAPACITY-CTRL`.
- **Retention bar:** Home skills are kept if lower 95% CI of `SEP-HEAD − FREE > 0` and `SEP-HEAD − BEST ≥ −0.10` (with `SEP-HEAD` expected to match `BEST` exactly, and `SEP-HEAD − FROZEN-SHARED` showing whether the Crafter head alone harms home performance).

---

## Method & Compute
- Follow `V2-10` hygiene: checks script (`All: PASS`, including 0k `BEST` equivalence on held-out states and planner-gradient-zero check), `analyse_v211.py` committed before data, machine specs logged, blind recompute by a fresh session before final findings.
- Compute pool: Oracle (`16` threads), Google (`8` threads, download before ~15 Dec), and Uzbekistan PC (`desktop-b9pa260`, low priority).
