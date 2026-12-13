# V2-22 draft: can Bob's own little pull grow into a goal? (DRAFT, not frozen)

**Status:** draft, 13 Dec 2026, for the council and the creator. The creator (13 Dec): "yes go ahead" to this direction
(the assistant's proposal after V2-21). No code or data before the creator's sign-off on the frozen plan.

## Why
- V2-21 (`V221/findings.md`) read Bob from the inside. The nearest thing to "his own" is a quiet, feeling-free pull to
  the **edge of the known** (cells next to unseen or stale places; the ring weights of W0+). In the untrained brain
  (BEST) and plain learning (FREE) it outlives every need (C2 +0.13, +0.18) and is not his curiosity feeling, but it is
  **too weak**: removing it changes his choices less than matched noise (C1 fails). Learning to prepare for winter made
  it weaker.
- GPT's three levels (V2-21 council): structural independence (yes), causal independence (partly), **functional
  autonomy** (untested). Allport (1937): a habit that began by serving a drive can become a motive of its own. The
  classic test is **outcome devaluation**: make the habit pay, then stop the pay, and see whether it continues.

## The question
If going to the edge of the known **pays** for a while, does the feeling-free pull grow strong enough to move Bob (C1),
and **does it stay after it stops paying**, even when it costs him?

## Worlds (one new law; a general law, not a named thing)
- **HOME:** W3r's RM world as V2-9/V2-15 learn in (reflexes on, no seasons).
- **EDGE:** HOME plus one law: **new food appears in places nobody has looked at for a long time.** Every 50 steps, one
  food item appears on a random open cell whose staleness (Bob's own map age, as the world records it) is in the top
  quarter; it disappears if not eaten within 200 steps. (Numbers fixed in the frozen plan; chosen so that EDGE adds about
  as much food as one extra regrowing patch, reported before data.)
- **EDGE-COST (test only):** HOME where stepping onto a cell that was unseen or stale costs 1 extra energy (exploring
  costs and never pays).

## Arms (BEST seeds 1-16; V2-9's FREE learning rule, unchanged)
| arm | phase A (pay) | phase B (devaluation) |
|---|---|---|
| **EDGE** | 500k steps in EDGE | 250k steps in HOME (the edge no longer pays) |
| **HOME** (control) | 500k steps in HOME | 250k steps in HOME |
Checkpoints: end of A, and B at 50k / 150k / 250k. Read-only tests at every checkpoint with V2-21's reader (frozen code).

## Measures (proposed)
- **Growth (end of A), EDGE − HOME, paired by seed:** (a) V2-21's C2 (target-ward change when W0+ is removed, sated
  steps) and C1 (vs matched noise); (b) where the pull is stored: the sizes of W0+ (ring), Wc and Ws towards stale cells;
  (c) time near the edge when sated.
- **Persistence (the primary):** at B 250k, EDGE's frontier pull when sated (C2, and the share of sated steps spent at the
  edge) minus HOME's: **the pull outlives its pay if the lower end > 0** — and its decay curve over B.
- **Cost:** in EDGE-COST (no learning), sated: steps onto stale cells and energy spent there, EDGE − HOME at B 250k.
- **Not a need prior:** the pull must not be stored as hunger (Ws towards stale cells), else it is "food learned at the
  edge", not a motive.
- Home skills (V2-7's battery) beside every result.

## Expected (the assistant, before data)
The pull grows in A (EDGE > HOME, C2) 70%, and passes C1 25%. It is stored mostly in curiosity (Wc) or hunger (Ws)
rather than W0: 55% (then it is a learned tool, not a motive). It persists after devaluation at B 250k: 35%. It survives
the cost test: 20%.

## Cost and machines
2 arms x 16 seeds x 750k steps = 24M steps (similar to V2-17), plus reader tests: about a day on Oracle and Google while
the credits last (~19-20 Dec; everything downloaded by 15-16 Dec); the PC as backup.

## Questions for the council
1. Is "food appears where nobody has looked for long" a fair, general law that makes the edge pull pay, without
   writing the answer? Is the amount right?
2. Is devaluation-by-moving-home the right test of functional autonomy, or does it only measure slow forgetting?
   What would separate "a motive of his own" from "a habit that has not been unlearned yet"?
3. Where should the pull be allowed to live? If learning puts it into curiosity (Wc) or hunger (Ws), is that a failure
   of the test or an answer?
4. Anything that would make the result uninterpretable?
