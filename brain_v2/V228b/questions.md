# V2-28b: delayed poison that truly costs (FROZEN)

The creator's yes, 15 Dec 2026: "yes go ahead with V2-28b". A follow-up to V2-28 (tag V228-done) with **one change: the
sickness costs more than the meal gave**, so eating the poison is a net loss. Everything else is V2-28's frozen plan
(`../V228/questions.md`): the world, the three credit rules, the arms, the tests, the measures, the statistics.
No new round-table: the design is V2-28's, reviewed by GPT, Gemini, DeepSeek and Grok; only one number changes, and the
reason for the change is V2-28's own finding. Tag `V228b-frozen`; any change into `amendment.md` before the data it touches.

## Why
V2-28: the meal memory blamed the right food in all 16 seeds (poison − safe hurt +0.28 / +0.14) but Bob did not eat it
less (MEM − NOW poison bites −0.15 at D 14, +0.17 at D 42). With H = 30 a poison bite was +30 now and −30 later: energy
neutral, so reward never asked the planner to use the hurt channel (the inside read: hurt pull −0.06 / −0.03 vs V2-27's
−0.58). The creator's note (15 Dec): "main factor not only pain or harm but the mistake's cost effect". Here the mistake
costs.

## Changes from V2-28 (only these)
1. **Sickness size H:** the pilot picks **the largest H in {40, 45, 50}** with mean survival >= 0.70 at D_long and the
   poison eaten in >= 0.50 of lives (V2-28's rule; seeds 101-104, the untrained childhood brains, test lands 910001-050).
   V2-28's pilot already showed H = 30 -> 0.990 and H = 60 -> 0.535. None of the three passes -> stop, back to the creator.
2. **Delays reused:** D_short = 14, D_long = 42 (V2-28's pilot; the inter-meal interval is measured with the poison
   harmless, so it does not depend on H). Copied into `output/pilot/delays.json`.
3. **New adult lands:** 87,000,000 + 1,000 seed + life (never used before). Test lands, home lands, seeds 1-16, the
   C++ step-5 childhoods, 1M adult steps: as V2-28.

## Primary, guard, secondaries
Exactly V2-28's: **poison bites per 1,000 living steps, MEAL-MEMORY − HURT-NOW, at D_short and D_long**, paired by seed,
one-sided percentile bootstrap (10,000, default_rng(0)), Holm over the two; guard on safe bites (lower end > −20% of
HURT-NOW's mean). Secondaries as V2-28 (MEM − SHUF; means; the table's hurt; home survival vs V2-27's HURT brains;
self-testing, exploratory).
**Added, descriptive only:** each arm's poison bites per 1,000 here minus the same arm and seed in V2-28 (does a real
cost change behaviour at all, in any arm?).

## Expected (the assistant, before data)
MEM fewer poison bites than NOW: at D_short 55%, at D_long 40%. Every arm eats less poison than in V2-28: 75%. Guard
holds: 65%. Clear self-testing: 10%.

## Named limits
As V2-28. The pilot uses the untrained brain, so the chosen H may be survivable for a brain that learns but hard for one
that does not; this is intended (a mistake must cost something real).

## Method
`v228b.py` runs V2-28's code (`../V228/v228.py`, unchanged) with the output folder, the adult lands and the pilot's H set
changed. Checks before data (`checks_v228b.py`): V2-28's five checks re-run under V2-28b's settings (zero check,
sickness exactly D steps after a bite, MEM rule, SHUF rule, determinism) plus: the chosen H is lost exactly at bite + D;
adult lands differ from V2-28's. The analysis (`analyse_v228b.py`) committed before data; the blind recompute.
