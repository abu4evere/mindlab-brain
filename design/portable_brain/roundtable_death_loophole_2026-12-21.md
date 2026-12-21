# Council Round-Table: Bob's "Death Loophole" in SnakeWorld (2026-12-21)

**Prompt:** [council_death_loophole_q1.md](file:///D:/mindlab/design/portable_brain/council_death_loophole_q1.md)  
**Models reached:** ChatGPT, Gemini, DeepSeek (`grok.com` blocked on sign-up gate in Round 1).  
**Status:** Round 1 complete; each response is **that model's opinion, not sign-off**.

---

## 1. Code-Check Summary (Verified Against Frozen Code)

1. **Why `Value` reached `-136.5` (ChatGPT & Gemini RIGHT; DeepSeek WRONG on this point):**
   - `Agent.learn` computes `r = 10.0 * (felt(needs_before) - felt(needs_after)) + lp_sig` (`portable/agent.py#L434`), and `Replay` uses `r = 10.0 * (felt(needs_before) - felt(needs_after))` (`portable/agent.py#L513`).
   - Because `felt(needs) in [0, 1]` and `r` is a telescoping difference, the true discounted return of `felt` differences is bounded roughly in **`[-10, +10]`** (and even `-1.28/step` at `gamma = 0.97` would only be `-42.7`).
   - Therefore **`-136.5` is NOT a valid fixed point** (contra DeepSeek) — **ChatGPT and Gemini correctly spotted** that `Value` (`MLP([24, 32, 1])` with `16` replay updates/step, no target network, and a moving `GRU` latent `z`) is **also suffering TD(0) drift / over-extrapolation**!
2. **Respawn transition in `Replay` (checked `portable/run.py` & `snake_viewer.py`):**
   - `run_life` breaks on `obs2.done` and does **not** call `agent.learn(obs_dead, a, obs_fresh_spawn)`. So the literal `(1.0 -> 0.30)` respawn step is not stored in `Replay`.
   - However, on the fatal step (`obs2.done == True`), `Value.td_update(z, r, z_after)` still bootstraps `r + 0.97 * v(z_after)` with **no terminal mask**, and `agent.h` / `agent.z` carry into the next life.
3. **`ButtonWorld` `done` conflates death and time limit (`portable/worlds/buttons.py#L164`):**
   - `ButtonWorld` sets `self._done = True` both on starvation (`hunger >= 1.0 - 1e-9`) AND on reaching `3,000` steps (`survived`).
   - **DeepSeek's warning is verified true:** masking `Value` blindly on `obs.done` would treat surviving to step `3,000` in `ButtonWorld` as terminal death (`0` future value), unless death vs. time-limit truncation are distinguished.

---

## 2. Where the Models Agree vs. Disagree

- **All 3 agree:** `ActionModel + NeedHead` learned the wall crash accurately (`+0.801`); the failure is in `Value` / reward objective + missing terminal handling, NOT in `Encoder`, `ActionModel`, or `imagine.plan`. All 3 reject `agent.reset()` and reject hardcoded fear/wall penalties.
- **Where they differ on what to test first:**
  - **ChatGPT & Gemini:** Isolate **terminal masking (`target = r` on true termination)** first (before changing the reward formula), and check `Value` TD drift (target network / lower `gamma`). ChatGPT predicts terminal masking alone under a negative-valued objective could still make death look attractive (`0` vs negative continuation) — which would cleanly separate the two bugs.
  - **DeepSeek:** Change both at once — terminal masking **plus** a level-based comfort reward `r = c_alive - scale * felt(needs)` so being alive and comfortable is positive (`> 0`).

---

## 3. Verbatim Round 1 Responses (Opinions, Not Sign-Off)

### ChatGPT (`https://chatgpt.com`, Instant mode — opinion, not sign-off)
Verdict: Bob's problem is not that he failed to understand danger. It is that his optimization objective can make death preferable to continued existence. His action model appears to understand the physical consequences correctly. We should investigate the valuation system before changing his intelligence or learning architecture.

1. First, challenge the diagnosis
There is a mathematical red flag that deserves attention before any architectural change.
Bob's current reward is `r_t = 10(F_t - F_{t+1})` where `F_t = sum_i n_{i,t}^2`.
For SnakeWorld, assuming hunger is bounded between 0 and 1, the discounted cumulative return from this reward alone must remain between approximately -10 and +10. This follows from the telescoping structure of the reward, even with discounting.
Therefore, a learned value of -136.51 is not a legitimate estimate of accumulated hunger-change rewards.
Unless curiosity, reward scaling, or some other contribution changes that bound, something is numerically or structurally wrong in the value-learning pipeline.
I would distinguish two problems:
- Objective failure: Death followed by respawn can become advantageous.
- Learning failure: Value predictions appear to have drifted far outside the plausible return range.
Fixing one does not necessarily fix the other.

2. Comparing the proposed solutions
- Change-based reward: Insufficient alone
- Negative level-based reward: Insufficient alone
- Positive comfort reward: Recommended
- Terminal TD backup: Necessary for an episodic objective
- Explicit death penalty: Avoid initially
- Brain reset: Reject

3. Death belongs to the body, not the brain
I agree with the creator's principle, but we must distinguish brain continuity from bodily continuity.
Bob can retain his weights, memory, replay buffer, curiosity statistics and recurrent state while the value function stops counting the future rewards of a dead body:
`target = reward + gamma * (1 - done) * next_value`
This does not require resetting Bob's brain.
However, `done` must represent a generic bodily termination signal, not a SnakeWorld-specific instruction. Do not use `max(needs) >= 1.0` as a substitute. Maximum hunger does not necessarily mean death in every possible world.

4. Should Bob receive rewards for being alive?
I favor testing normalized comfort as a fundamental drive: `r_t = 1 - (1/N) sum_i n_{i,t}^2`.
Under this objective: comfortable existence produces positive value; hunger reduces the value of existence; eating restores the capacity to experience comfort; death ends future bodily comfort.
Also, without terminal handling, even this reward could encourage death if respawning restores comfort faster than eating.

5. Investigate Value, Replay and Planner
Audit: Value targets vs mathematically possible returns; reward scaling; whether death transitions dominate replay; stale GRU latent states in replay; online TD runaway; planner leaf units; respawn transitions. Eventually, the action model may need a generic learned continuation prediction `p_continue`, but not in the first experiment.

6. Recommended first experiment: `DEATH-1: Terminal-aware Value backup`
`target = r + gamma * (1.0 - done) * value(z_next)` (and preserve `done` in replay). Keep everything else frozen.
Prediction: Terminal masking may stabilize some value errors, but it may actually make death more attractive under the current negative-valued objective. A terminal state with zero continuation can appear better than a living state with negative continuation. That would be an informative failure. The next experiment would compare the existing reward against positive normalized comfort, with terminal handling held constant.

---

### Gemini (`https://gemini.google.com`, Auto mode — opinion, not sign-off)
This is a classic reward-design + non-terminal backup bug—and the numbers you measured expose a second, quieter issue underneath it in Value.

1. Diagnosing the Exact Math (-136.51 Isn't From Hunger Creep)
Before picking a fix, look at the scale of `v(turn_left_next) = -136.51` with `gamma = 0.97` (discount horizon `1 / (1 - 0.97) = 33.3`):
- Normal hunger creep: `+0.005/step` around hunger = 0.5 gives `r ≈ -0.05/step` -> steady-state value only `-1.7` to `-3.3`, nowhere near `-136.51`.
- Frequent wall deaths: `-9.0` every 6-8 steps averages `-1.28/step` -> steady-state value `≈ -42.7`, still 3x smaller than `-136.51`.
So `v ≈ -136` means Value is almost certainly diverging or over-extrapolating under your continuing TD(0) loop (non-linear `MLP([24, 32, 1])` + `gamma = 0.97` + high replay ratio + no terminal cut + moving GRU state `z`). When all alive states sink toward `-136`, any less-visited or freshly-reset state (`wall_next`) naturally floats above them (`-120.18`), turning suicide into a `+16.3` value gain that easily beats the `-9.0` immediate sting.

2. Comparing Options A, B, and C
- (A) Level-based comfort/pain reward (`r = c - scale * felt(needs)`): fixes "living is negative", but without terminal masking death can still be a cheap shortcut when hunger is high.
- (B) Terminal backup on `done`: `target = r if obs2.done else r + gamma * v_next` is the mathematically clean way to break the respawn loophole without calling `agent.reset()`.
- (C) Value / Replay Drift Controls: adding target-network smoothing (or clipped TD targets / lower gamma) keeps `v(z)` bounded to the actual return scale.

3. Recommended Minimal Change (Test First)
Change only one thing first: Mask the bootstrap on `obs2.done` (and never store the death -> respawn transition in Replay).
Why test this before changing the reward formula to Option (A):
- Cleanest isolation: severs the causal link between crashing and respawn without altering Bob's built-in `felt(needs)` drive.
- Instant diagnostic: if `v(wall_next)` drops to `~ -9.0` and stops floating `+16.3` above `turn_left_next`, you confirm the loophole was the respawn backup; if `v(turn_left_next)` still sinks to `-136`, the remaining bug is pure TD divergence in Value/Replay (fixable by a target network or lower gamma).
Risks: in ButtonWorld, avoid masking on time-limit truncation; in ACL with level-based reward, tune `c` carefully so Bob doesn't sit still.

---

### DeepSeek (`https://chat.deepseek.com` — opinion, not sign-off)
1. Diagnosis Confirmed — and What's Actually Broken
Two things are compounding: (1) the reward is a difference, so "alive and slowly getting hungrier" is scored as continuous punishment (`r ≈ -0.015/step`, dragging `v` down); (2) death is a free reset that `Value` bootstraps through (`target = r + gamma * v(z_next)`). Note `ActionModel` is fine (`Δhunger = +0.801` for wall).

2. Comparing the Options
- (A) Level-based comfort reward `r = c_alive - scale * felt(needs)`: right reward shape so living comfortably is positive, but alone it still bootstraps through death.
- (B) Terminal backup `target = r + gamma * (1 - done) * v(z_next)`: `done` is already part of `obs` and means "this transition has no successor in this body", not `agent.reset()`.
- (C) Other contributors: crash transitions saturating the 5,000-step replay buffer; depth-3 lookahead at `gamma=0.97` amplifying leaf `v` bias.

3. Recommended Minimal Change to Test First
One change, two lines: terminal masking `target = r + gamma * (1.0 - done) * v(z_next)` PLUS level reward `r = c_alive - reward_scale * felt(needs_after)` (e.g. `c_alive = 1.0`).
What could break:
- ButtonWorld: if `done` conflates episode time-limit truncation with true termination, masking on `done` will bias `v` downward at the horizon — split `done` vs `truncated` if needed.
- ACL: if `c_alive` is too high relative to `scale`, Bob could become overly passive.
