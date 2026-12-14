# V2-25: the fly's trick for learning without forgetting (PLAN, ready to freeze; not frozen)

**Status: written after the round-table (`roundtable_v225_2026-12-14.md`, 3 rounds; GPT, Gemini, DeepSeek; Grok in
rounds 1-2), 14 Dec 2026. It waits for the creator's yes, then is tagged `V225-frozen`.** Changes go into `amendment.md`.

## Question
Bob cannot learn a second world without losing the first (CX3: home 0.99 → 0.01 after Crafter). The fruit fly's
mushroom body keeps memories apart by expanding each input into a large, sparse code: different inputs light up
different neurons, and only the active neurons' synapses change (Shen, Dasgupta & Navlakha, arXiv 2107.07617). **Does
giving Bob's filters such a sparse code let him learn a conflicting new world while keeping home?**

## World B: DARK (a real conflict the brain can perceive)
- Home rewards going to the unseen and the stale (curiosity). In DARK, **stepping into a never-seen cell costs energy**
  (the amount set by the DENSE pilot below so that DARK is survivable and learnable), so that home lesson becomes harmful.
- **The perceivable cue:** in DARK, never-seen cells' staleness channel reads 0 instead of 1 (the body senses nothing
  there); the unseen channel still reads 1. Only the perceived map changes; the world's curiosity and its reward use the
  true staleness. Without a cue the two worlds would ask opposite values of identical inputs: a contradiction no brain
  could keep (GPT, round 2). A script showed the pattern cue halves the sparse code's home/DARK overlap (0.58 → 0.29 on
  fully unseen patches) where a plain dimming would not (Gemini, round 3).
- The colour-swap world was dropped (colours are relearned every life; no conflict for the brain), and so was the
  costly-shelter world (the sleep reflex would interfere). **Crafter** stays a separate external check (DENSE only, as a
  calibration of the known forgetting wall), never pooled with DARK.

## The brains (each retrained from scratch with the same childhood recipe, BEST's: V2-8, 4M home steps)
| arm | what the filters read | role |
|---|---|---|
| DENSE | today's 45-number patch plus a constant 1 (no separate biases br, bp) | Bob's architecture |
| FLY | the patch and the constant (46 inputs) through a fixed random sparse projection into 1,800 units, each sampling 6 inputs with positive random weights; the top 45 (2.5%) stay active, deterministic tie-breaking | the test |
| RANDOM-TOPK | the same 1,800 units and activation rule, but the 45 active units picked by a deterministic hash of the patch (the same patch always gets the same units; similar patches get unrelated ones) | sham: sparsity without similarity preservation |
| FLY-FROZEN-SHARED | FLY, with the shared hand, critic and planner numbers frozen during DARK | diagnostic: interference outside the filters |
16 seeds each. Plain SGD as Bob's (no momentum or weight decay: an inactive unit's weight does not move). The shared
hand, critic and planner numbers learn in every arm except the diagnostic.

## Phases
1. **DENSE pilot (the gate, before the full study):** 4 pilot seeds; DARK's energy cost chosen from {4, 6, 10} by a rule
   fixed before the pilot: the largest cost at which DENSE gains ≥ +0.30 DARK survival over its untrained start. The
   full study runs only if, at that cost, DENSE also loses ≥ 0.25 home survival after DARK. Otherwise it returns to the
   creator.
2. **Home childhood:** 4M steps, every arm, the same recipe and lands.
3. **DARK:** 1M steps (snapshots at 250k, 500k, 1M: retention is tested at each, since sparsity may delay forgetting
   rather than prevent it).
4. **Tests, learning off:** home (Bob's fresh lands 910001-910050, reflexes on) and DARK (fresh lands), 50 lives each.

## Primary
**Keeping:** home fresh-land survival after DARK (1M), **FLY − DENSE**, paired by seed, one-sided 95% bootstrap lower
end > 0, **and** FLY really learned DARK: FLY's DARK survival gain over its own pre-DARK brain ≥ +0.30, and FLY − DENSE on
DARK survival lower end > −0.10 (no "keeping home by learning nothing").

## Secondaries
- FLY − RANDOM-TOPK on keeping (is it the fly's similarity-preserving code, not sparsity alone?).
- FLY-FROZEN-SHARED − FLY (how much forgetting happens outside the filters).
- Retention curves at 250k / 500k / 1M; home learning cost of each code (home survival before DARK).
- Mechanism (measured, not gated): map-wide union of active units per step, per-cell home/DARK overlap (especially for
  never-seen cells), dead and hub units, ties.
- The Crafter calibration (DENSE): the known wall, for reference.

## Expected (the assistant, before data)
The DENSE gate passes: 60%. FLY keeps home better than DENSE (the primary): 35% (GPT's final estimate 35%). FLY beats
RANDOM-TOPK on keeping: 40%. FLY learns home as well as DENSE: 60%.

## Claims, limited in advance
No WIDE arm: FLY vs RANDOM-TOPK tests locality, FLY vs DENSE the whole architecture; the study does not separate
sparsity from expansion size. One conflict (DARK), one cue, one world.

## Compute and method
In the C++ engine (step 4: same results as the Python), on the PC and the Uzbekistan PC after the clouds stop
(18 Dec). Checks before data (the sparse code exactly as specified, the cue only in the perceived map, inactive units
untouched by SGD, a tiny job end to end); the analysis committed before data; the blind recompute.
