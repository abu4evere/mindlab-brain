# V2-29: the delay wall: does feeling the predicted sickness now make Bob care? (DRAFT v1, not frozen)

Draft 16 Dec 2026, after the creator's "lets shelve SHAPE-1b and go with the delay wall". Goes to the advisers, then to
the creator; frozen only on the creator's yes. (The two-Bobs study, earlier pencilled as V2-29, becomes V2-30.)

## Why
V2-28 and V2-28b: when a food makes Bob sick 14 or 42 steps after the bite, his meal memory blames the right colour
(the table "knows": poison hurt 0.44 vs safe 0.13 at D 14), the planner sees that blame as a map channel, and still Bob
eats the poison as often as the safe food, even when it truly costs (survival 0.99 -> 0.90-0.94). It is the brain that
walks to the poison, not the reflex (post hoc). In V2-27 the same channel worked when the harm came at once. So the wall
is the delay: actor-critic learning (discount 0.97) does not tie "stepped onto the blamed colour" to a loss 14-42 steps
later. **Knowing is there; caring is not.**

Paper 1 found the same shape in winter: looking further ahead did not help, but **a forecast felt now** did (V2-17:
the forecast of hunger counts in the drive). Animals bridge long food-to-sickness delays the same way: after one
sickness, the food's taste itself becomes unpleasant (conditioned taste aversion; Garcia and Koelling 1966): the
prediction is felt at the next bite, not hours later.

## Question
If Bob feels his own predicted sickness **at the moment he eats** (a felt cost the size of what his table expects),
does he learn to eat the poison less? And is it the right knowledge that does it, or any felt cost?

## The world: V2-28b's, unchanged
Bob's home world plus SAFE and POISON food patches (2 x 2 each, fixed, colours dealt per land); a poison bite gives +30
now and costs H = 50 energy exactly D steps later; D = 14 (short) and 42 (long), H, D and every other setting from
V2-28b's frozen plan and pilot (amendment A1). Test lands 910001-050 as V2-28b, 50 lives per brain, learning off
across lives, the table restarting each land and learning within it.

## The new piece: FELT (a written body rule; no new free number)
A **felt-sickness store** S (energy units). At each bite of colour c: S += p(c) x H, where p(c) is the meaning table's
current "hurt" for c (what Bob expects). Every step S fades x 0.98 (the meal memory's own fade). At each real sickness:
S = max(0, S - H) (the expected sickness has come). The drive is computed on the felt energy E - S instead of E, so a
bite of a blamed colour hurts **now**, by about what it will cost later; when the sickness comes, the felt part is used
up, so the pain is moved earlier, not doubled. The real energy, the body and the reflexes are unchanged; only the drive
(the reward Bob learns from) feels S. With H = 0, S is always 0 and FELT is MEM exactly (zero check).

## Arms (16 seeds; C++ step-6 adult engine, V2-28b's loop: 1M adult steps in this world, then tests)
| arm | hurt credit (the table) | felt store | discount |
|---|---|---|---|
| **MEM** | meal memory (V2-28b) | none | 0.97 |
| **FELT** | meal memory | from the table | 0.97 |
| **FELT-SHUF** (control) | shuffled blame (V2-28b's SHUF) | from that table | 0.97 |
| **FAR** (the other route) | meal memory | none | 0.99 |
Each at D = 14 and 42: 4 x 2 x 16 = 128 jobs. The childhood brains are V2-28b's (the same seeds).

## Primary
**Poison bites per 1,000 living steps, FELT - MEM**, at D 14 and at D 42, paired by seed, one-sided percentile bootstrap
(10,000, default_rng(0)); Holm over the two (smaller p <= 0.025, larger <= 0.05). **Guard (needed for a YES at that
delay):** safe-food bites per 1,000, FELT - MEM, 95% lower end above -20% of MEM's mean (not by avoiding both foods).

## Secondaries
- **The right knowledge:** FELT - FELT-SHUF, poison bites, at each delay.
- **Looking further:** FAR - MEM, poison bites, at each delay (Paper 1's other route).
- Safe bites, all meals, survival, sicknesses per 1,000; the table's final hurt (poison vs safe); the felt store's
  mean; per arm and delay. Against V2-28b's MEM (same code path, same seeds): reproduction check.
- Home survival (home world, no new foods) vs V2-27's HURT brains (no loss: lower end > -0.03).
- Self-testing pass-up rate (V2-28's definition), descriptive.

## Expected (the assistant, before data)
FELT fewer poison bites than MEM: D 14 70%, D 42 55% (blame is weaker at 42: +0.16). FELT beats FELT-SHUF: 60%. FAR
fewer than MEM: 20%. Guard holds: 75%.

## Named limits
The felt rule is written (like V2-17's), not learned; its size comes from the table and H, its fade from the meal
memory; one poison and one safe food; Bob alone; D fixed within a world; the felt store needs the table to blame the
right colour first, so FELT can only be as good as the knowing.

## Method and compute
The C++ step-6 engine (V2-28b reproduced there: tag CPP6-done) gains the felt store and a discount setting; checks
before data: zero check (H = 0: FELT = MEM bit-identically), the store's rules step by step against a Python
reference, FAR changes only the discount, determinism, a short MEM run equal to V2-28b's engine path. Analysis script
committed before data; blind recompute after. Jobs: about 10-25 minutes each in C++; 128 jobs fit the two clouds' last
day (they stop 18 Dec) if frozen by the morning of 17 Dec; otherwise the Uzbekistan PC after V2-24b.
