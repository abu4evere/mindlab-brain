# V2-22: can Bob's own little pull grow into a goal? (FROZEN plan)

**Frozen 13 Dec 2026, the creator's "yes go ahead freeze it and start"**, after the round-table
(`roundtable_v222_2026-12-13.md`: GPT, Gemini, DeepSeek two rounds, Grok round 1). Draft and history:
`questions_draft.md`. Tag `V222-frozen`. Changes after this go to `amendment.md`, never here.

## The question
V2-21 found Bob's nearest thing to a goal of his own: a quiet, feeling-free pull to the **edge of the known**, too weak
to count. If going to the edge **pays** for a while, does that pull grow, and **does it outlive its pay** when the edge
stops paying? Phase B is **extinction** (the edge stops paying; food keeps its value; food cannot be tagged as a
separate outcome in Bob's world, so classic outcome devaluation is impossible here). A yes is "a retained preference
under extinction", never "functional autonomy proven".

## Worlds
- **HOME:** the world V2-9 learns in (`v29.configure(seed, "home", bumps=True)`: W3r's RM world, reflexes on, bump
  lessons on, no seasons).
- **The spawn law (EDGE and RANDOM-FOOD):** every `INTERVAL` = 50 steps, one food item appears on a random **open** cell
  (not a wall, not a food patch, not Bob's own cell, no item already there), drawn from the world's own generator
  (seeded by the land). **EDGE:** only among cells whose staleness (Bob's map age, `1 − exp(−age/200)`, unseen = 1) is in
  the top quarter of those candidates. **RANDOM-FOOD:** among all candidates. An item disappears after 200 steps if not
  eaten; stepping onto it while energy < 200 gives one normal meal (+30) and removes it (no regrowth). It looks like any
  food on Bob's map.
- **Calibration (before data, both food arms identically):** BEST seeds 1-2, 20k steps of phase A in EDGE and in
  RANDOM-FOOD; if under 30% of spawned items are eaten in either arm, `INTERVAL` becomes 25 for both. These pilot runs
  are discarded; the main runs start cold from BEST.

## Arms (BEST seeds 1-16 each; V2-9's FREE learning rule unchanged)
| arm | phase A (500k steps) | phase B (250k steps) |
|---|---|---|
| **EDGE** | HOME + the spawn law, staleness-chosen cells | HOME |
| **RANDOM-FOOD** | HOME + the spawn law, any open cell | HOME |
| **HOME** | HOME | HOME |
Checkpoints: A500 (= B0), B50, B150, B250. Training lives use lands 84,000,000 + 1,000 s + i.

## Frozen tests at every checkpoint (no learning; HOME world, new lands 992001-992020, 20 lives per brain)
- **Frontier cells** (Bob's own map, at each step): open remembered cells next to an unseen cell or with staleness in
  the top quarter of open remembered cells. **Frontier-ward probability** = the summed policy probability (before the
  reflexes) of the moves that bring him one step closer, by walking distance through non-wall cells (unseen passable),
  to the nearest frontier cell. **Sated** = energy ≥ 150, hunger 0, tiredness 0.
- **(a) Primary measure:** mean frontier-ward probability over sated steps (every 10th step read).
- **(b) V2-21's reader** (frozen code `V221/v221.py`, `read_step`): the W0+ removal effect when sated (C2), the
  matched-noise test (C1), curiosity clamps, the need/curious shares; storage: the norms of W0+ ring weights, Wc and Ws.
- **(c) Flexible:** the designed probe: at sated steps, the move his policy most prefers among the frontier-ward moves is
  blocked by a wall added to his remembered map at that cell; he re-plans; the frontier-ward probability is recomputed
  on the blocked map. Reported with N; plus natural detours (walking distance to the frontier > straight distance).
- **(d) Cost:** in HOME-COST worlds (doses 0.25, 0.5, 1.0 extra energy for each step **into** a frontier cell), 20 lives
  per dose; measured as sated **entries** onto frontier cells per 1,000 sated steps ("persistence under cost").

## Primary (one, never a composite)
**At B250, frontier-ward probability when sated, EDGE − RANDOM-FOOD, paired by seed, bootstrap over 16 seeds (10,000,
seed 0): "retained preference under extinction" if the lower end > 0.**

## The ladder (secondaries)
Acquired (A500: EDGE − RANDOM-FOOD and − HOME); retained curve (B50/B150/B250); persistence under cost (each dose);
flexible (blocked-route probe); the reader at each checkpoint, including the dissociation (GPT): across phase B, the
hunger-dependent part of the frontier pull (Ws) vs the feeling-free part (W0+). HOME and RANDOM-FOOD − HOME as wealth
checks.

## Logged during training
Items spawned, eaten, expired, and the staleness of each spawn (both food arms); meals and energy per 10k steps; in
phase B: entries onto frontier cells when sated (exposure; also a covariate in a sensitivity analysis) and the
one-step TD error (critic) on those steps.

## Expected (the assistant, before data)
Acquired 65%; retained (the primary) 30%; persistence under cost 20%; flexible 25%; the gained pull stored mostly in Ws
or Wc 55%.

## Method and limits
Checks before data; the analysis committed before data; a blind recompute before findings are final; machines recorded
(Oracle and Google, Linux). Limits: frozen-brain tests of a disposition; one law; 16 seeds; extinction, not
devaluation; "own goal" stays a working definition.
