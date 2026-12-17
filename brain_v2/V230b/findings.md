# V2-30b findings: a surer blame

**Answer: NO at both delays.** Blaming only the bites the memory is sure of kept almost all of the poison avoidance
(poison -64% / -71% against HAZ, 16/16 brains, taken when offered 0.04; SURE keeps 96-97% of BLAME's reduction) and
survival held, but Bob still ate less of the good foods (safe -16% / -25%, all meals -21% / -28%): guards 1 and 3 fail.
The surer blame recovered only a little of the overreach. **What remains is a general "don't bite", not blame on the
wrong bites:** SURE blames about one bite per sickness, almost always the poison, yet Bob still refuses safe food next
to him far more often than HAZ (0.26 vs 0.36, 0.23 vs 0.35).

Plan: `questions.md` (tag `V230b-frozen`); `amendment.md` (A1 build notes). Checks 10/10 on Azure and Google. Runs: 100
jobs on Google, 17 Dec 2026, none failed. Numbers: the frozen `analyse_v230b.py` -> `findings_numbers.md`.
**Blind recompute** (`recompute_v230b_blind.md`): the same verdicts; under the frozen definition of the rates (the mean
of per-life rates, V2-29's) its numbers equal the frozen analysis's; under its own pooled reading every pass and fail is
the same. Reuse: BLAME reruns byte-identical, HAZ re-tests identical (92,800 values).

## Primary: poison per 1,000 living steps, SURE - HAZ (frozen definition)
| delay | HAZ | SURE | difference [95%] | p | guards failed | sicknesses blamed | verdict |
|---|---|---|---|---|---|---|---|
| 14 | 10.84 | 3.94 | -6.89 [-7.85, -5.85] | 0.00002 (16/16) | 1 safe (-16%, lower -2.50 vs -2.37), 3 all meals (-21%) | 69% | **NO** |
| 42 | 11.89 | 3.45 | -8.44 [-8.83, -8.02] | 0.00002 (16/16) | 1 safe (-25%), 3 all meals (-28%) | 73% | **NO** |

Passed: ordinary meals, selectivity (poison taken when offered -0.19 / -0.26), specificity (SURE - SURE-RAND poison
-7.6 / -6.7), survival (+0.008 / +0.020). At delay 14 the safe guard missed narrowly.

## What happened (secondaries)
- **The threshold fixed a little:** SURE - BLAME safe +0.98 [+0.50, +1.57] and all meals +4.2 [+2.3, +6.3] at delay
  14; at delay 42 safe +0.19 [-0.04, +0.41], meals +0.8 [-0.3, +1.9]. Safe taken when offered rose only 0.02-0.04.
- **Random blame again collapsed Bob** (SURE-RAND survival 0.19, half his bites forced by the reflex) and cut all meals
  about as much as SURE did: the drop in eating follows the dose of blame steps more than their target.
- **The first sickness of a life was never blamed** (as designed); 69-73% of all sicknesses, 78-82% of the later ones,
  were.
- **Smart-leaning again:** poison taken when offered, fed 0.17 -> 0.03; at energy 100-125 0.86 -> 0.37 and 0.90 ->
  0.26; at 80-100 0.95 -> 0.75 and 0.96 -> 0.69; starving about 0.99 in every arm.

## Reading (after the data, labelled as such; not tested)
Pushing down the *move* that took the bite teaches "don't bite" in general, because the actor's weights are shared
across foods; making the blame surer does not stop that. The next step should leave the bite move alone and change
**what the poison's colour means**: the blame goes into the poison's own value on Bob's map (its hurt channel), so the
map says "this food is bad" and the planner avoids it, while the other foods keep their value. That is taste aversion as
animals have it: the taste becomes bad, eating does not.
