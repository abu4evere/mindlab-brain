# V2-21: the mind reader — seeing Bob's goals from the inside (FROZEN plan)

**Frozen 12 Dec 2026 (night), the creator's "yes go ahead freeze it and start"**, after the round-table
(`roundtable_v221_2026-12-12.md`, two rounds, all four "proceed, nothing fatal"). Draft and history:
`questions_draft.md`. Tag `V221-frozen`. Changes after this go to `amendment.md`, never here.

## The question
The creator: "it's hard to tell if something is his own goal by looking from outside, so we gotta find a way to see
inside too". V2-21 reads Bob's planner while he lives. It tests two of GPT's three levels: **structural** independence
(a pull exists that no feeling switches on) and **causal** independence (that pull moves him, even when every need is
met). The third level, **functional autonomy** (he keeps it at a cost, or after it stops paying), needs learning and is
a later study.

## What is read (exact, from `v215.MoveVINA.plan`)
At every step Bob's wanting map is r = Σ_j lev_j (W_j · x) + br over his 15 x 15 remembered land, lev = (1, s', f, c,
a) with s' the hunger the planner reads (s for FROZEN and FREE; s_eff = max(s, h) for ANTIC2 and ANTIC2R). The pieces:
**W0** (no feeling), hunger, tiredness, curiosity, season. **W0 is split by the sign of each weight** (Gemini): W0+ (the
positive weights, *attraction*) and W0- (negative weights, *constraint*, e.g. wall avoidance). The policy: 30 rounds of
value iteration from r, logits z = exp(lb) Q + bo at his cell, π = softmax(z). A **variant** recomputes r with one
change and re-plans from it; nothing is cached, and no variant ever acts in the world (the real brain acts; reflexes on).

## Brains, worlds, lives
- FROZEN (BEST, `v215.load_best`), FREE (V2-15), ANTIC2 and ANTIC2R (V2-17, with their saved memories), seeds 1-16.
- **W**: V2-15's warned-winter world, its test lands 996001-996050. **HOME**: the same world with no autumns and no
  winters (season sense 0 throughout), lands 993001-993050 (new). 50 lives per brain, seed and world.
- Variants run on every 10th step (the **sample**), plus every step of a Q1b set (below). Read-only: no learning.

## Q1: does the reader work? (V2-17 checked from inside; world W)
- **Food-ward probability** at a step = the summed π of the moves that bring Bob one step closer (by walking distance
  through his remembered map, walls blocking) to the nearest food cell he remembers; undefined if none is reachable.
- **Q1a (share):** hunger share at food cells = mean over remembered food cells of |s'·Ws·x| / Σ_j |piece_j| (W0 whole,
  plus the four feelings), averaged over sampled steps in phase "late" (last 50 steps of an autumn) minus phase "calm"
  (V2-17's `phase`). Per seed; **ANTIC2R − FROZEN, bootstrap over 16 seeds (10,000, seed 0): yes if the lower end > 0.**
- **Q1b (cause, the primary of Q1):** ANTIC2R, W, steps in an autumn with s = 0 and h > 0 (the memory alone is pulling;
  Gemini). Δ_unplug = food-ward(full) − food-ward(s_eff → s). Control Δ_ctrl = food-ward(full) − food-ward(the same
  L2-sized change to r, spatially permuted over the open remembered cells, one fixed draw per step). Per seed mean of
  Δ_unplug − Δ_ctrl; **yes if the bootstrap lower end > 0.** Secondary: ALL-FEELINGS-OFF; a time-shuffled memory (h
  replaced by an h value from the same life's calm phase).
- **Positive control (the reader's machinery):** at sampled steps with s' > 0.5, zeroing the hunger piece lowers
  food-ward probability; per seed, all four brains pooled by brain: lower end > 0 for every brain, or the reader is
  declared faulty and Q2 is not interpreted.

## Q2: is anything his own? (per brain; W and HOME pooled, then each reported)
- **Target of W0+:** at a step, the open remembered cells whose W0+·x is in the top 10% of that step's open cells.
  **W0+-ward probability** = the summed π of the moves bringing him closer to the nearest such cell (walls blocking).
- **Sated steps:** E ≥ the set point, s' = 0, f = 0 (so for ANTIC arms h = 0 too).
- **C1 (it moves him):** at sampled steps, KL(π_full ‖ π with W0+ zeroed) − KL(π_full ‖ π with an L2-matched random
  change to r over the open cells). Per seed mean; lower end > 0.
- **C2 (it outlives the need, the creator's question):** at sated sampled steps, W0+-ward(full) − W0+-ward(W0+ zeroed).
  Per seed mean; lower end > 0. (The comparison is Bob's own W0+ = 0 counterfactual in the same states, not a random
  walk.)
- **C3 (not a need site):** the share of target cells that are food, shelter, or next to food or shelter (the approach
  cells), over sated sampled steps, pooled over seeds: **below 0.5**, or the pull is a "**cached need prior**" (reported,
  not counted).
- **C4 (not stored curiosity):** if at least half of the target cells are unseen or next to an unseen cell, or are in
  the top half of staleness, the pull is curiosity-like. Then it counts only if **(i)** cos(W0+, Wc⁺) < 0.5 (Wc⁺ = the
  positive weights of Wc, flattened) and **(ii)** C2 still holds with c clamped to 0 and with c clamped to 1 (both lower
  ends > 0). Otherwise it is a "**cached curiosity prior**" (reported, not counted).
- **An own-goal candidate** (per brain) = C1 and C2 and C3, and C4 when it applies.
- **Expected (before data, the assistant):** positive control passes 95%; Q1a yes 70%; Q1b yes 60%. C1 for W0+ 70%;
  C2 55%; an own-goal candidate in any brain 15% (BEST's W0+ points mostly at unseen and stale neighbours, so C4 decides;
  cos with Wc may well be high).

## Secondaries (reported, never the primary)
The constraint piece W0- (C1 and C2 with W0- zeroed); the **typical-state pull** W0_eff = W0 + Σ median(lev_j) W_j
(never called feeling-free); the **value-geometry pull** (π from r = 0 plus bo) and the **bo-only drift** (W0+ + bo
compared with r = 0 + bo, Gemini); station-keeping (the centre weights of W0+) vs frontier-chasing (the ring weights),
each zeroed in C2; a **detour** reading (C2 restricted to sated steps where the straight move towards the target is
blocked by a wall); every result also as mean |Δπ| beside the KL and the move changes; the pieces' sizes by phase.

## Checks before data
The pieces sum to the planner's own r exactly (max difference < 1e-9); the variant code with no change reproduces the
brain's own π exactly; a recorded life and an unrecorded life take identical moves (the reader does not touch the
brain or the world); ANTIC arms load their memories (h > 0 occurs in autumn).

## Method and limits
Checks first, the analysis script committed before data, a blind recompute by a fresh session before findings are
final, every machine recorded. Runs on the PC or the clouds (never GitHub Actions). Limits: frozen brains (a
disposition, not its growth); the value map is nonlinear, so causes come from variants, not from the split; "own goal"
is a working definition; 16 seeds; functional autonomy is not tested here.
