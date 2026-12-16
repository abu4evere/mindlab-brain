# V2-29 findings: the delay wall, with the predicted sickness felt at the bite

**Answer: NO at both delays.** Feeling the predicted sickness at the bite did not make Bob avoid the poison; it made
him feel sick from all his food and die more often.

Plan: `questions.md` (tag `V229-frozen`; the creator's "yes freeze it and start the build"); `amendment.md` (build
notes: adult lands 88,000,000, the definitions, the V2-27 reference wording). Checks before data 12/12 on both clouds
and V2-28b's 9/9 on the new build. Runs: Oracle 107 and Google 53 jobs, 16 Dec 2026, none failed. Numbers:
`findings_numbers.md` (the frozen `analyse_v229.py`, committed before data). **Blind recompute** by a fresh agent from
the plan, the build notes and the raw files only (`recompute_v229_blind.md`): every number identical; data checks clean
(160 files, 50 lives each, the same lands in the same order; every brain had new-food bites, so no pair was left out).

## Primary: poison share of new-food bites, FELT - MEM (16 seeds, paired)
| delay | MEM | FELT | difference [95%] | p (exact sign-flip) | guards: poison/1000, safe/1000, survival | verdict |
|---|---|---|---|---|---|---|
| 14 | 0.4640 | 0.4595 | -0.0045 [-0.0099, +0.0010] | 0.072 (10 of 16 lower) | +0.43 fail; +0.39 ok; -0.105 [-0.141, -0.073] fail | NO |
| 42 | 0.4874 | 0.4715 | -0.0159 [-0.0218, -0.0105] | 0.00002 (16 of 16) | +0.88 [+0.29, +1.45] fail; +1.09 ok; -0.262 [-0.307, -0.216] fail | NO |
At delay 42 the share fell a little (Holm passes), but FELT ate **more** poison per 1,000 steps, not less, and lived far
less often: two guards fail, so no YES at either delay.

## What happened (secondaries, and a look after the data labelled as such)
- **Every felt arm lost survival, right or wrong:** delay 14: MEM 0.914, FELT 0.809, BLIND 0.848, WRONG 0.830; delay
  42: MEM 0.919, FELT 0.656, BLIND 0.547, WRONG 0.617. It is the felt cost itself, not its knowledge, that hurt.
- **Not colour-specific:** FELT - BLIND +0.010 [+0.006, +0.014] at 14 (BLIND lower), -0.003 [-0.009, +0.003] at 42.
  FELT - WRONG: +0.007 at 14, -0.013 [-0.017, -0.009] at 42 (the only sign of right knowledge, and small).
- **Looking further (FAR, discount 0.99) did best:** share -0.011 [-0.017, -0.005] (p 0.003) and -0.007 [-0.012,
  -0.002] (p 0.010); poison bites per 1,000 fell by 3.1 and 1.8; survival 0.961 and 0.925 (not worse). But it ate less
  of everything (meals per 1,000 about 51 against 62): mostly eating less, only slightly more selectively.
- **Why (post hoc, after the data):** the meal memory blames whatever was eaten before a sickness, the ordinary food
  too; so every ordinary meal carried a felt cost (about 5.6 at delay 14, 7.1 at 42, per bite; BLIND about 10). At
  delay 42 Bob felt on average 21-25 energy poorer than he was, all the time; felt energy was below 150 at 84-89% of
  bites (MEM 59%). The felt arms ate as much as before (meals 63-68 per 1,000), but died far more often, mostly in mid
  life (median death step about 900-1,000 at delay 42, against about 250 for MEM). The table "knew" poison from safe
  (hurt at the bites: 0.39 against 0.12 at 14; 0.27 against 0.14 at 42), but not poison from **everything else**.
- The ledger worked as built (mean felt cost per poison / safe bite: FELT 18.8 / 6.0 at 14; WRONG swapped, 5.8 / 21.1;
  BLIND about 10 on every food). Home survival: no loss in any arm against V2-27's HURT brains.
- Learning curves: converged in every arm but BLIND at delay 14.
- Reference: immediate harm (V2-27) cut poison bites from 17.6 to 6.4 per 1,000.

## Against my guesses before freezing
FELT lower share at 14: 65% (no); at 42: 50% (a little lower, but failing its guards); FELT below BLIND 55% (no);
below WRONG 60% (only at 42, small); FAR below MEM 20% (yes, but by eating less); guards hold 75% (no).

## What it means (my reading)
A feeling helps only as much as the knowledge under it is sharp. Bob's delayed blame separates poison from safe food
but spreads onto his ordinary food, so a feeling built on it became a general malaise: everything he ate made him feel
sicker, his own sense of energy was pushed down, and he died more. Paper 1's felt forecast worked because hunger's
forecast was specific to the warning; here the forecast of sickness was not specific to the poison. Animals avoid
this: taste aversion sticks mostly to new or unusual foods, not familiar safe ones. Next candidates (not chosen): feel
only what is worse than usual (a food's blame above the average food's), or a one-time bad taste at the bite that
leaves the sense of energy true.

## Limits
The felt link is written; one poison and one safe food; Bob alone; D fixed within a world; the blame rule is V2-28's
meal memory; the post hoc reading of why (above) was not pre-registered.
