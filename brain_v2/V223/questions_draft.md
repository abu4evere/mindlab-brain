# V2-23 draft: a faster sense of tomorrow (DRAFT, not frozen; no council yet)

**Status:** draft, 13 Dec 2026, prepared while V2-22 runs; next in the creator's plan order after V2-22. Nothing built.
Needs the council and the creator's yes on a frozen plan.

## Why
- V2-17: a slow memory of his own hunger, felt and hurting (ANTIC2R), made Bob fill up before a warned winter.
- V2-20: it holds untrained in longer winters, three winters and scarcer food, but **not with a warning half as long**
  (SHORT, 100 steps instead of 200: P2 +0.0, no anticipation in the probes). Felt hunger rose later and lower in SHORT
  (late-warning h about 0.10 vs about 0.22 in LONG).
- The likely reason is speed: the memory reads **slow traces of the body with one time constant (100 steps)**
  (`V217/v217.py`, `TAU_TR = 100`). A 100-step warning is over before a 100-step trace has risen far.

## The question
If Bob's hunger memory can read the body at **several speeds** (fast and slow traces, as real brains keep both), does
he prepare for a short warning too, without losing what he does with a long one?

## Arms (BEST seeds 1-16; V2-17's training otherwise unchanged)
| arm | the memory's input | role |
|---|---|---|
| **ANTIC2R** (V2-17's saved brains, retested) | traces at 100 steps | the baseline |
| **MULTI** | traces at 25, 100 and 400 steps (each body level) | the test |
| **MULTI-SHAM** | the same three traces, each fed a time-shuffled copy of the body levels | the sham (more inputs, no timing) |
Trained as V2-17 in world W (warning 200), then tested untrained in W and SHORT (warning 100), with V2-20's probes.

## Measures (proposed)
- **Primary:** in SHORT, energy at winter onset, MULTI − ANTIC2R (lower end > 0), and MULTI − MULTI-SHAM.
- **Must not lose:** in W, MULTI's onset energy and survival not below ANTIC2R's by more than a margin fixed in the plan.
- **Inside (V2-21's reader):** in SHORT's late warning, the hunger share of the pull at food and the memory-unplugged
  effect, MULTI vs ANTIC2R; which trace the memory's weights lean on.

## Expected (the assistant, before data)
MULTI fills up in SHORT above ANTIC2R: 50%. MULTI beats its sham: 45%. No loss in W: 70%.

## Open questions for the council
1. Is a fixed bank of three time constants a fair "general law of the body", or should the time constant itself be
   learned (or inherited and evolved, option B)?
2. Is the time-shuffled sham right, or should it be the same three traces with all three at 100?
3. Should SHORT stay test-only (zero-shot), or should one arm also train with mixed warning lengths?

---------------------------------------------------------------------------------------------------------------------
# SHARPENED DRAFT (13 Dec evening, before the council; the creator: "go ahead with V2-23")
- **Memory input now (V2-17):** x = (1, the body now: s, f, c, a, e; one slow trace of each at time constant 100) = 11
  weights (`V217/v217.py`, `features`, `TAU_TR = 100`), TD(0) with discount 0.995, felt hunger h above its baseline.
- **Arms (BEST seeds 1-16, 1M adult steps in W, V2-17's ANTIC2R rule: felt and hurts, otherwise unchanged):**
  - **MULTI:** traces of each body level at time constants **25, 100 and 400** (x has 1 + 5 + 15 = 21 weights).
  - **SAME** (the sham): three traces of each level, **all at 100** (also 21 weights): the same number of inputs and
    learning, no difference in speed.
  - **ANTIC2R:** V2-17's saved brains (11 weights), retested; the baseline.
- **Tests (no learning), V2-20's code and lands:** W (warning 200), SHORT (warning 100), SHORT-AO (autumns, no winters)
  and SHORT-WO (winters, no autumns), 50 lives per brain and condition.
- **Primary:** in SHORT, energy at winter onset, **MULTI − SAME**, paired by seed, bootstrap over 16 seeds: lower end > 0.
- **Key secondaries:** SHORT onset MULTI − ANTIC2R; survival past the last winter in SHORT; the SHORT probes (AO gain −
  WO gain: anticipation); **no loss in W** (MULTI − ANTIC2R onset energy, lower end above −10); which trace speeds the
  memory leans on (weights by time constant); V2-21's reader in SHORT's late warning.
- **Machines:** Oracle, Google, and the Uzbekistan PC at full capacity at night (the creator, 13 Dec).
