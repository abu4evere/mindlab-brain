# V2-29b: a richer memory for the delay wall (DRAFT v1, not frozen)

Draft 16 Dec 2026, after V2-29 (tag `V229-done`) and the creator's "lets give Bob that richer memory for the delay
wall". Goes to the advisers, then to the creator; frozen only on the creator's yes.

## Why
V2-28, V2-28b and V2-29: Bob's only tool for "what made me sick" is a fading list of recent meals (each bite's weight
falls x 0.98 per step; a sickness's blame is split by that weight). Two faults follow, both visible in V2-29's data:
1. **Recency, not cause:** the most recent meals take most of the blame. At delay 42 the guilty bite weighs
   0.98^42 = 0.43 against about 1 for a meal just before the sickness, so the poison's blame is weak (hurt 0.27 against
   0.14 for safe food).
2. **No track record:** a food eaten about 100 times a life without trouble (the ordinary food) still takes blame
   whenever it was eaten before a sickness. In V2-29 the felt cost built on that blame landed on all food (about 6-7 per
   ordinary bite), Bob felt 20-25 energy poorer all the time at delay 42, and he died more. A feeling is only as good as
   the knowledge under it.
Animals do better: a sickness is blamed mostly on a food that is unusual or suspicious, and much less on familiar
foods that have been safe (latent inhibition in taste aversion).

## Question
If Bob remembers each meal (what, where, when) and each colour's record, and blames a sickness by how suspicious each
recent food already is rather than by how recent it was, (1) does he **know** more sharply which food is the poison,
and (2) with that sharper knowing, does feeling the predicted sickness at the bite (V2-29's ledger) now make him
**avoid** it, without the malaise?

## The world: V2-28b's, unchanged (as V2-29)
Home world plus SAFE and POISON patches; a poison bite gives +30 now and costs H = 50 exactly D steps later; D = 14 and
42; the same lands, lives and tests as V2-29.

## The new memory: EPI (episodic meal memory with suspicion-weighted blame; written, as MEM was)
- Every bite is stored for the life: (step, colour, place). Each colour keeps its record: bites b(c) and blame s(c).
- A colour's suspicion: q(c) = (s(c) + 1) / (b(c) + 2) (a new colour starts at 0.5; a colour eaten often without
  blame drifts towards 0).
- At a sickness, the bites of the last 200 steps (the meal memory's window, as MEM) share the blame in proportion to
  their colour's suspicion: bite i gets q(c_i) / (sum of q over those bites); each colour's s(c) gains its bites'
  shares. No recency weight.
- The meaning table's "hurt" for c is q(c): the planner's map channel and the felt lookup read it, exactly where they
  read MEM's hurt. Everything else (the planner, the body, the reflexes, the brain) is unchanged.
- Zero check: with H = 0 there is no sickness, s stays 0, and EPI's hurt is (0 + 1) / (b + 2) for every colour; the
  check is instead that EPI with blame split by MEM's trace weights reproduces MEM's table exactly.

## Arms (16 seeds, D 14 and 42; the C++ adult engine, V2-29's loop: 1M adult steps, then tests)
| arm | the blame memory | felt ledger (V2-29) |
|---|---|---|
| MEM | V2-28's fading meal list | none |
| EPI | episodic, suspicion-weighted | none |
| MEM-FELT | fading meal list | yes |
| EPI-FELT | episodic, suspicion-weighted | yes |
MEM and MEM-FELT are V2-29's MEM and FELT (same code, seeds, lands and tests): reused, not rerun, if a short rerun of
two seeds reproduces them exactly. New jobs: EPI and EPI-FELT, 2 x 2 x 16 = 64.

## Primary (two tests; Holm)
1. **Knowing sharper:** the table's hurt at the moments of new-food bites, poison minus safe, EPI - MEM, and poison
   minus ordinary food, EPI - MEM (both must be higher), at each delay (paired by seed; exact sign-flip p).
2. **Caring:** EPI-FELT - MEM in the poison share of new-food bites, with V2-29's guards (poison bites per 1,000 fall;
   safe bites within -20%; survival not lower by more than 0.03), at each delay.

## Secondaries
EPI-FELT - EPI (does feeling add avoidance once knowing is sharp?); EPI-FELT - MEM-FELT (does sharper knowing remove
the malaise? survival, felt energy, liability on ordinary bites); EPI - MEM in the poison share (does sharp knowing
alone, without feeling, change eating?); the table's hurt for each food at the end of lives; learning curves; home
survival.

## Expected (the assistant, before freezing)
Knowing sharper: 80% at D 42, 60% at D 14 (MEM's recency fault is worst at 42). Caring (EPI-FELT avoids the poison
with the guards): 40%. Sharp knowing alone changes eating: 15% (V2-28b's lesson: knowing is not caring).

## Named limits
The memory and its blame rule are written, not learned (like MEM); the prior (1, 2) is a choice; one poison, one safe
food; Bob alone; D fixed within a world; the felt link is V2-29's.

## Compute
64 jobs of about 25 minutes (C++). The clouds are busy with V2-24b seeds 5-8 until they stop on 18 Dec; the Uzbekistan
PC runs V2-24b seeds 1-4. Where V2-29b runs is decided after the freeze (possibly the clouds' spare cores, or after
V2-24b).
