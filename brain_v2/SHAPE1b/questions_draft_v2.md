# SHAPE-1b: one brain, worlds of 2 to 5 dimensions made equally hard (DRAFT v2, not frozen)

History: v1 (16 Dec 2026, `questions_draft_v1.md`) -> the advisers' round 1 (GPT, Gemini, DeepSeek, Grok;
`roundtable_shape1b_2026-12-16.md`) -> v2. Frozen only on the creator's yes. Paper 2's "any dimension" evidence.

## Why
SHAPE-1 answered YES and YES: one unchanged 83-number brain lives in 2D, 3D and 4D box worlds and in one it did not grow
up in. But its higher worlds were smaller boxes, so they were easier (a random walker lived 84% of lives in 4D, 96% in
5D); 5D could not be judged, and dimension was confounded with distance. Most brains also lived almost every life, so
"equally good" could not be judged either.

## Question
When lattice worlds of 2, 3, 4 and 5 dimensions are made equally hard, (1) does the one unchanged brain live in each,
(2) does it live in each one it did not grow up in, without retraining, and (3) when food is scarce enough that even the
script sometimes dies, **does it live equally well in all of them**?

**What this can and cannot show (said in advance):** in a lattice, more dimensions come with more links per place and,
at a matched distance to food, many more places. These travel together. The study tests the brain against the whole
bundle; two test-only controls (DEG and VOL, below) show which part of the bundle any difference comes from. The claim,
if YES: "one architecture lives and transfers across 2D-5D lattice worlds of matched difficulty, equally well off the
ceiling", not "dimension has no effect".

## The worlds
**Main worlds: wrap-around lattices (tori)**, no boundary, every place exactly 2d links. About 10% walls, redrawn until
the open places connect; otherwise SHAPE-1's world (one shelter; three food patches of 4 linked places that move twice
per life at least 5 links away; regrowth R = 200; life 3,000; the same body, reflexes, meaning table).
**Size rule (fixed now):** per dimension, the smallest side from the menu (2D 14, 20, 28, 40; 3D 6, 8, 10, 13; 4D
4-7; 5D 3-6) at which RANDOM survival is at most 0.10 and ORACLE at least 0.90. The exploration (no brain; 30 lands
used by no study; `../SHAPE/explore_tori.py`) gives:

| world | side | places | links | RANDOM | ORACLE | distance to nearest food | mean path | diameter |
|---|---|---|---|---|---|---|---|---|
| T2 | 14 | 196 | 4 | 0.00 | 1.00 | 3.6 | 7.0 | 14 |
| T3 | 8 | 512 | 6 | 0.07 | 1.00 | 3.3 | 6.0 | 12 |
| T4 | 6 | 1,296 | 8 | 0.00 | 1.00 | 3.5 | 6.0 | 12 |
| T5 | 5 | 3,125 | 10 | 0.00 | 1.00 | 3.8 | 6.0 | 10 |

The rule matches the distance to food and the path length; it does not match places (16x in 5D) or links (2.5x).
RANDOM at 0 is a floor, not a fine match; the HARD condition below is where difficulty is compared off the floor and
off the ceiling.

**HARD (test only; brains never grow up in it):** the same worlds with food regrowing more slowly. Rule (fixed now): one
regrowth R from the menu 300, 400, 600, 800, 1,200, the smallest at which ORACLE survival is between 0.60 and 0.90 in
every main world on the pilot lands; if no single R does, each world gets the smallest R that puts its ORACLE in that
band (recorded before any brain).

**Controls (test only):**
- **DEG:** a 2D torus with king's moves (8 links per place, like T4), sized by the same size rule. A brain that does
  worse in T4 than T2 but as well in DEG as T2 points at volume, not links.
- **VOL:** a 2D torus of 56 x 56 = 3,136 places (like T5's 3,125) with 48 food patches (16 times 3, so food is about as
  close as in T2). A brain that does worse in T5 than T2 but as well in VOL as T2 points at links, not size.
ORACLE and RANDOM are measured in each control; if a control breaks the size rule's band (RANDOM above 0.10 or ORACLE
below 0.90), it is reported with that caveat, not changed.

## The brain: SHAPE-1's graph-Bob, with the review's fixes
The same 83 numbers; 30 rounds of value iteration over the whole graph (every diameter here is at most 14; DEG and VOL
are checked too); the same senses (each place's 5 channels, mean and max over its links); the same childhood (BEST's
recipe: 4M steps, parent fading by 2.4M, Y and FR replay, the kept copy by BEST's rule, `w3k.life_hook`). Fixes from
SHAPE-1's review (its amendment A3): (1) training lands from a seed sequence (study, world, seed, life), so no two seeds
share a land; (2) colours dealt per land; (3) the move bias's minus log k with k = the number of links of the place
(here 2d, or 8 in DEG), with nothing remembered about walls in it; (4) the action draw sized to the action set; (5) a
safety copy every 500,000 steps, resumed after a crash. **"Learning off" in tests** means the 83 weights are frozen; as
in every Bob study, the meaning table and the map memory still fill within each life (that is sensing, not training).
**Engine change for VOL:** the number of food patches becomes a setting (check: with 3 patches, lives identical to
before).

## Arms (childhoods)
- **G** (graph-Bob) grown in T2, T3, T4, T5: 16 seeds each (64 childhoods).
- **NO-PLAN** (the same brain, 0 rounds of planning) in T2 and T5: seeds 1-8 each, paired with G (16 childhoods).
- Dropped (advisers): SHAPE-1's box brains in tori (it would test an engine difference as much as a brain).
- Not added, with reasons: stopping value iteration early (it changes the brain and its learning; the compute fits);
  a fixed-volume design as the main one (to keep places equal, food density must differ: a confound of its own; VOL
  answers the volume question); DEEP, GRID-Bob, MEAN-only (as v1).

## Tests
100 fixed fresh test lands per world (the same for every brain and script), one life each, learning off, sampled
actions. Every G brain is tested in T2-T5 (normal and HARD), DEG and VOL; NO-PLAN brains in their own world (normal and
HARD); ORACLE, RANDOM and the scripted parent on every test land. Measures per life: survival to step 3,000 (primary),
mean energy, meals per 1,000 steps, reflex shares (steps and meals), **time to the first meal, places visited by step
500**. Brain share = (brain - RANDOM) / (ORACLE - RANDOM), not clipped, with raw survival always beside it.

**Bootstrap (all intervals):** two levels, 10,000 resamples, default_rng(0): brains (within each source world) and test
lands (the same resampled lands for every brain and for ORACLE and RANDOM, so the baselines' uncertainty is carried).

## Primary (three tests; Holm on their p's: smallest <= 0.0167, next <= 0.025, last <= 0.05; intervals descriptive)
1. **Lives in 2 to 5 dimensions (normal):** in each of T2-T5, the 16 native brains' mean brain share is above 0.5.
   p = the largest of the four one-sided p's.
2. **Lives untrained in each other dimension (normal):** for each of the 12 directed pairs (grown in s, tested in t,
   s != t, s and t in T2-T5), the 16 brains' mean brain share in t is above 0.5. p = the largest of the twelve. No
   pooling: one failing pair fails the test.
3. **Equally good off the ceiling (HARD):** for each of T3, T4, T5, the native brains' mean raw survival minus T2's is
   inside [-0.10, +0.10] (two one-sided tests; p = the largest of the six). Margin: 0.10 of survival, one life in ten;
   it is fixed now (±0.05 would be unpowered once survival leaves the ceiling).
A primary whose world fails its pilot rule reads "not testable", never YES.

## Secondaries
The full tables (every grown-in x tested-in pair, normal and HARD: share, raw survival, energy, meals, reflex shares,
time to the first meal, places visited by 500); the worst directed pair; transferred minus native per target;
equivalence on normal tests and on mean energy in HARD (same margin rule: 10% of ORACLE's energy); NO-PLAN against G
in T2 and T5 (normal and HARD); DEG and VOL against T2, T4 and T5 (which part of the bundle any difference follows);
native share against log(places) and against links (with four worlds these move together; reported, not tested); the
scripted parent on the test lands; what the filters learn per world.

## Pilot (before brains; all results recorded; then the plan is complete)
1. The size rule on 50 pilot lands per world (fresh, not the exploration's). If a world breaks the rule there, the
   next size up (recorded, before any brain).
2. The HARD regrowth rule on the pilot lands.
3. DEG's size by the rule; VOL's ORACLE and RANDOM.
4. The scripted parent survives at least 0.5 in each main world, or stop and return to the creator.
5. A timing run (100,000 childhood steps per world; also 8-10 jobs at once on the machine that will run them).

## Build checks (before data)
SHAPE-1's five engine checks on the tori (value iteration = the grid planner on T2 with straight links; backprop against
finite differences; the C++ world against the Python reference step by step, including wrap-around, king's moves and
48 patches; determinism; ORACLE and RANDOM run everywhere) and: the 3-patch zero-check; resume after a simulated crash
gives a finished brain; no two seeds share a training land (checked on all lands used). Analysis script committed
before data; a blind recompute after.

## Compute
Childhoods about 0.75 h (T2), 2.2 h (T3), 6.8 h (T4), 20 h (T5) each: G about 480 core-hours, NO-PLAN about 80 (no
value iteration, cheaper in T5). Tests: about 64 brains x 6 worlds x 2 conditions x 100 lives, a few hours. Machines:
the Uzbekistan PC after V2-24b (about 10 jobs at once, 2-3 days), Oracle's always-free 2 cores, OSPool if approved (a
5D childhood as resumed pieces under 10 hours). Never GitHub Actions; nothing heavy on the creator's PC. If compute runs
short, cut in this order before data: NO-PLAN T5, the VOL control, then seeds 16 -> 12 in T2-T3 only.

## Power note
SHAPE-1's native shares had 95% intervals about ±0.02 to ±0.07 with 16 brains, mostly near the ceiling. Off the ceiling
(HARD), brain-to-brain spread will be larger; with a spread of 0.10-0.15 in survival, the 90% interval of a difference
of two 16-brain means is about ±0.06-0.09 before land resampling: inside ±0.10 if the true difference is near 0, not if
it is 0.05 or more.

## Expected (the assistant, before freezing)
Primary 1: 75%. Primary 2 (all 12 pairs): 55%. Primary 3: 40% (more places and links may cost a little once food is
scarce). NO-PLAN clearly below G in T2 and T5: 80%. If T5 is worse than T2, VOL also worse (volume, not links): 60%.

## Named limits
Lattice "dimension" only; dimension, links and places travel together in the main worlds (the controls separate them
only as tests, not as childhoods); one body; the oracle is a script; HARD is one kind of scarcity (slower regrowth);
test lands are shared by all brains (resampled in the bootstrap).
