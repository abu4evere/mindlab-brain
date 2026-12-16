# SHAPE-1 findings: one brain, worlds of 1 to 5 dimensions

**Answer: YES and YES.** Told only which places connect to which, one unchanged 83-number brain with Bob's body,
needs, memory and way of learning (1) lives in worlds of 2, 3 and 4 dimensions, and (2) lives in a dimension it did not
grow up in, without retraining. Both primaries pass by a wide margin (every one-sided p < 0.0001; Holm rejects both).

Plan: `questions.md` (tag `SHAPE1-frozen`), amendments A1 (1D has no walls), A2 (the creator, after the pilot: the
primaries on 2D-4D, because 5D failed the meaningful-world rule; 1D reported), A3 (an independent code review, before
any data: two certain flaws kept and reported, analysis secondaries added). Data: 96 childhoods of 4M steps and their
tests on Oracle (64) and Google (32 + scripts), 16 Dec 2026, none failed (`output/`). Analysis: `analyse_shape1.py` ->
`analysis.json`, `findings_numbers.md`. **Blind recompute** by a fresh agent from the plan alone
(`recompute_shape1_blind.md`): every number identical; data checks clean (102 files, 50 lives per world, the same 50
lands in the same order everywhere).

## The worlds on the test lands (ORACLE and RANDOM survival to step 3,000)
| world | ORACLE | RANDOM | gap | reading |
|---|---|---|---|---|
| 1D | 0.00 | 0.00 | 0.00 | nobody lives: untestable (the energy budget along one line) |
| 2D | 1.00 | 0.00 | 1.00 | hard, clean |
| 3D | 1.00 | 0.34 | 0.66 | |
| 4D | 1.00 | 0.84 | 0.16 | easy; thin gap (pilot lands 0.30): one lost life moves a brain's share by 0.125 |
| 5D | 1.00 | 0.96 | 0.04 | too easy to read (as the pilot said) |
| IRR | 1.00 | 0.00 | 1.00 | hard, clean |

## Primaries (brain share = (brain - RANDOM) / (ORACLE - RANDOM); 95% bootstrap over brains)
| | 2D | 3D | 4D | verdict |
|---|---|---|---|---|
| 1. native (16 brains) | 0.964 [0.945, 0.980] | 0.996 [0.991, 1.000] | 0.867 [0.789, 0.938] | **YES** |
| 2. grown in the other two (32 brains) | 0.966 [0.955, 0.976] | 0.981 [0.972, 0.989] | 0.914 [0.859, 0.961] | **YES** |

Raw survival: native 0.96 (2D), 1.00 (3D), 0.98 (4D); transferred 0.97, 0.99, 0.99.

## Secondaries
- **The clean worlds carry the result.** In 2D and the irregular world a random walker never survives. Brains grown in
  2D live 0.96 in 2D and 0.94 in IRR; brains grown in IRR live 0.93 in IRR and 0.92 in 2D; 3D brains 0.98 and 0.97;
  4D brains 0.95 and 0.89; 5D brains 0.83 and 0.72 (the weakest teacher world is the easiest one).
- **Transferred minus native share:** 2D +0.002 [-0.017, +0.024]; 3D -0.015 [-0.026, -0.006] (slightly worse, small);
  4D +0.047 [-0.043, +0.141]. Moving between dimensions costs about nothing.
- **Planning matters where the world is big:** NO-PLAN (same brain, no lookahead) against graph-Bob, seeds 1-8 paired:
  2D survival 0.728 vs 0.975, -0.248 [-0.315, -0.190], every seed lower. In 5D, +0.020 (0.998 vs 0.978): in a world of
  243 places with diameter 10, looking ahead does not help.
- **The brain navigates, not the reflexes:** graph-Bob's reflexes decide 0.3-0.9% of steps and at most 1% of meals in
  2D-5D (at most 4.8% in IRR); high only in 1D and for RANDOM.
- **Body:** brains grown in 2D-5D or IRR keep mean energy 129-165 (ORACLE 159-162) and eat 33-44 meals per 1,000 steps
  (ORACLE about 34): they eat more often than the script and end close to it in energy.
- **1D:** the scripted parent failed there (pilot), so 1D brains learned little; they fail everywhere (share in 2D
  0.04). 1D brain shares in other worlds below -1 are artefacts of thin gaps (5D: gap 0.04).
- Filters per world (the kept copies' 83 numbers, mean and spread): in `analysis.json` (A3.filters_cs), for a later look.

## Against my guesses before freezing
Primary 1 YES (I gave 40%); Primary 2 YES (30%); 1D worst: yes (70%); NO-PLAN clearly below graph-Bob in 5D: **no**
(70%): the opposite, slightly above; reflex share of meals above half in some world: no (30%). I underrated the brain.

## Limits (to say whenever this is used)
1. **Dimension is confounded with size and distance.** The higher boxes are smaller and closer (4D 4⁴, 5D 3⁵), which is
   why 4D and 5D are easy and 5D could not be tested. The fair test is SHAPE-1b: distance-matched periodic worlds
   (tori), so that a 5D world is as hard as a 2D one.
2. **Seeds share some training lands** (A3.1): after life 1,000 a seed reuses the next seed's lands (same world). The
   brains differ in starting weights, random streams and timing; reported, fixed in later studies.
3. **Colours were not dealt per land** (A3.2): a pure relabelling for this brain; no effect; reported.
4. **The move bias's minus log k** counts moves not remembered as walls (as frozen, A3.3).
5. The 16-slot action buffer (A3.4): checked on all 8,948 IRR training lands used: at most 12 links, never exceeded.
6. Small worlds (about 200 places), straight links given by the world, one body, a scripted oracle, the same 50 test
   lands for all. The claim is that this embodied architecture lives across this family of graph worlds and moves
   between them untrained, not that a mind can live in any dimension.

## For Paper 2 ("laws may be bugs / any dimension")
This is the evidence that the brain's plan does not care about the world's geometry: it never needed "up, down, left,
right", only links, and what it learns in one shape works in another. The honest sentence: in 2D, 3D, 4D and irregular
worlds, and between them without retraining; 5D was too easy to judge; 1D is beyond this body's energy budget.
