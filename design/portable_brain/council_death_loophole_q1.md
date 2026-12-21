# Council Question (Round 1): Bob's "Death Loophole" in SnakeWorld

## 1. Context (Verified from Frozen Code & Runs)
We are building **Bob**, a small portable learning agent in pure NumPy (hand-written gradients) that must live unchanged in any world and body.
- **Shared Brain (`6,777` params):** `GRU encoder` (`3,384`), `ActionModel` (`2,560`), `Value` (`833`, `MLP([24, 32, 1])`), `Replay` (capacity `5,000`), and a `0`-parameter depth-3 beam planner (`imagine.plan`, `gamma = 0.97`, `reward_scale = 10.0`).
- **Per-Body Interface:** `Adapter`, `NeedHead`, `ProgressHeads` (action-aware + blind), and `LearningProgress` (`20`-visit blocks over explained error).
- **Hard Rules:**
  - **No gifts:** zero world-specific code, labels, coordinates, or heuristics.
  - **Built-in drives:** body feelings (`felt(needs) = sum(needs^2)`) + curiosity (`learning_progress`) only.
  - **No `agent.reset()` between lives:** "Death belongs to the body, not the brain."

## 2. What Happened in Our Second World (`SnakeWorld`)
We plugged the **unchanged Curiosity v1.1 Bob** (`6,777` shared + `6,372` Snake body = `13,149` total) into a gift-free `10×10` `SnakeWorld`:
- `24` egocentric ray senses (`8` rays × `[prox_wall, prox_body, prox_apple]` with occlusion), `1` hunger need (`+0.005`/step, `-0.35`/apple, starts at `0.30`), `3` anonymous turns (`left, straight, right`).
- Wall or self collision sets `hunger = 1.0` and ends the life (`obs.done = True`); the next life immediately starts (`body.reset()`) at `hunger = 0.30`.

**Observed across `150` consecutive lives (`seed=42`, `3,855` total steps):**
- **Lives 1–25:** mean `82.5` steps (max `217`), `1.40` apples/life (max `4`).
- **Lives 26–50:** collapsed to `43.9` steps, `0.44` apples (`23/25` wall deaths).
- **Lives 51–150 (`100` consecutive lives):** locked into **`6–8` steps/life**, `0.12–0.28` apples/life, **`100/100` wall deaths**.

## 3. Exact Verified Cause (Measured at Life 52, Step 5, Facing Wall)
Bob's `ActionModel + NeedHead` **accurately learned** that hitting the wall hurts:
- **Action 1 (Straight, into wall):** predicted `Δhunger = +0.801` (immediate reward `-9.0`)
- **Action 0 (Turn Left, safe):** predicted `Δhunger = -0.008` (immediate reward `~0.0`)
- **Action 2 (Turn Right, safe):** predicted `Δhunger = +0.098`

**Yet Bob chose Action 1 (Straight into the wall) anyway!** Why?
- `Value` estimated **`v(wall_next) = -120.18`** vs **`v(turn_left_next) = -136.51`** (`+16.3` higher for the wall!).
- That `+16.3` `Value` advantage overruled the `-9.0` crash sting.

**Why `Value` became higher for crashing than for living:**
1. Current reward is **change in felt badness**: `r = 10 * (felt(needs_before) - felt(needs_after))`. Since hunger slowly creeps up while alive, normal living generates steady negative rewards, dragging safe alive states down to `v ≈ -136`.
2. `Value.td_update(z, r, z_next)` has **no terminal flag** (`target = r + gamma * v(z_next)`). On death, `z_after` never suffers another hungry step, and the next life immediately respawns at `hunger = 0.30`.
3. As the creator put it: *"when he dies its hunger level goes down and he instantly spawns so there is nothing to be scared of."*

## 4. Questions for the Council (Round 1)
1. **How should we close this death/suicide loophole in the base brain** (portably, so it works in ButtonWorld, SnakeWorld, and future ACL with zero world-specific gifts)?
2. Compare these concrete options:
   - **(A) Level-based comfort/pain reward** (e.g., positive reward for being alive and comfortable minus felt badness, such as `r = c - scale * felt(needs)`), paired with what happens to `Value` on `done`?
   - **(B) Terminal backup on `done` vs. keeping "the brain is never told a life ended":** Should `Value.td_update` stop bootstrapping (`target = r`) when `obs2.done` is true (or when `max(needs) >= 1.0`), OR should a continuing brain never see `done`? If it never sees `done`, how can it avoid treating death+respawn as a free hunger reset?
   - **(C) Anything else in `Value` / `Replay` / `imagine.plan`** that caused `v(z)` to drift to `-135` in `~3,800` steps?
3. Recommend **one clean minimal change** to test first, and state what could break in **ButtonWorld** or **ACL** if we make it.
