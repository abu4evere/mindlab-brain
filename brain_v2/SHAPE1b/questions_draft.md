# SHAPE-1b: one brain, worlds of 2 to 5 dimensions made equally hard (DRAFT v3, SHELVED)


**SHELVED 16 Dec 2026 (the creator):** "I am feeling like our SHAPE experiment is not for our mission but more for
papers"; no result of SHAPE-1b would change what is built next. Kept ready (advisers' rounds 1-2 done, v3 not frozen)
for when Paper 2 or a reviewer needs it, or free compute appears. The PC time goes to the delay wall (V2-28b's open
problem).
History: v1 -> the advisers' round 1 -> v2 -> round 2 (GPT, Gemini, DeepSeek, Grok; `roundtable_shape1b_2026-12-16.md`)
-> v3 (16 Dec 2026). Frozen only on the creator's yes. Paper 2's "any dimension" evidence.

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
at a matched distance to food, many more places. These travel together. One control world (DEG: a flat world with as
many links per place as 4D) separates links from the rest; the number of places is not separated (a flat world as big as
5D's would be wider than 30 rounds of planning can reach). The claim, if YES: "one architecture lives and transfers
across 2D-5D lattice worlds of matched difficulty, equally well off the ceiling", not "dimension has no effect".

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

**DEG (a fifth world, grown in and tested in):** a 2D torus with king's moves (8 links per place, like T4), sized by the
same rule (menu 2D sides). It differs from T4 in places and in local shape (king's moves make triangles; a 4D lattice
has none): named.

**HARD (test only; no brain grows up in it):** the same worlds (and DEG) with food regrowing more slowly. Rule (fixed
now): from the menu R = 250, 300, 350, 400, 500, 600, 800, 1,000, 1,200, the smallest single R at which ORACLE survival
is between 0.70 and 0.80 in every main world on 100 pilot lands; if no single R does, each world gets the smallest R that
puts its ORACLE in that band (recorded before any brain). A world that no R puts in the band reads "not testable" for
Primary 3.

**Path check:** on every land used (training, pilot, test), the largest distance between open places, walls included,
must be at most 30 (the rounds of planning); any land above it is redrawn, and the count is reported.

## The brain: SHAPE-1's graph-Bob, with the review's fixes
The same 83 numbers; 30 rounds of value iteration over the whole graph; the same senses (each place's 5 channels, mean
and max over its links); the same childhood (BEST's recipe: 4M steps, parent fading by 2.4M, Y and FR replay, the kept
copy by BEST's rule, `w3k.life_hook`). Fixes from SHAPE-1's review (its amendment A3): (1) training lands from a seed
sequence (study, world, seed, life), so no two seeds share a land; (2) colours dealt per land; (3) the move bias's minus
log k with k = the number of links of the place (2d, or 8 in DEG), with nothing remembered about walls in it; (4) the
action draw sized to the action set; (5) a safety copy every 500,000 steps, resumed after a crash. **"Learning off" in
tests** means the 83 weights are frozen; as in every Bob study, the meaning table and the map memory still fill within
each life (sensing, not training).

## Arms (childhoods)
- **G** (graph-Bob) grown in T2, T3, T4, T5 and DEG: 16 seeds each (80 childhoods).
- **NO-PLAN** (the same brain, 0 rounds of planning) in T2 and T5: seeds 1-8 each, paired with G (16 childhoods).
- Dropped: SHAPE-1's box brains in tori (round 1); VOL (round 2: a flat world of about 3,000 places is wider than the
  planning reaches, and 48 food patches change foraging).
- Not added: stopping value iteration early (it changes the brain); a fixed-volume main design (food density would
  differ); DEEP, GRID-Bob, MEAN-only.

## Tests
100 fixed fresh test lands per world (the same for every brain and script), one life each (the policy's own randomness
is part of each life), learning off, sampled actions. Every G brain is tested in T2-T5 and DEG, normal and HARD; NO-PLAN
brains in their own world, normal and HARD; ORACLE, RANDOM and the scripted parent on every test land, normal and HARD.
Measures per life: survival to step 3,000 (primary), mean energy, meals per 1,000 steps, reflex shares (steps and meals),
time to the first meal, places visited by step 500. Brain share = (brain - RANDOM) / (ORACLE - RANDOM), not clipped,
with raw survival always beside it.

**Bootstrap (all intervals and p's):** two levels, 10,000 resamples, default_rng(0): brains (within each source world)
and test lands (the same resampled lands for every brain, ORACLE and RANDOM, so pairing is kept and the baselines'
uncertainty is carried). Percentile intervals (as in every Mind Lab study). A one-sided p = the share of resamples on
the wrong side of the bound.

## Primary (three tests; Holm on the three family p's: smallest <= 0.0167, next <= 0.025, last <= 0.05)
1. **Lives in 2 to 5 dimensions (normal):** in each of T2-T5, the 16 native brains' mean brain share is above 0.5.
   p = the largest of the four.
2. **Lives untrained in each other dimension (normal):** for each of the 12 directed pairs (grown in s, tested in t,
   s != t, both in T2-T5), the 16 brains' mean brain share in t is above 0.5. p = the largest of the twelve (an
   intersection test: one pair not shown means the transfer claim is not established; the worst pair is reported).
3. **Equally good off the ceiling (HARD):** a **competence gate** first: in every main world the native brains' HARD
   survival minus RANDOM's (paired by land) has a lower end above 0.20; if not, Primary 3 reads "no competence, not
   testable" (equal failure is not equal skill). Then, for each of T3, T4, T5, the native mean HARD survival minus T2's
   is inside [-0.10, +0.10] (two one-sided tests; p = the largest of the six). The margin is a practical one, one life
   in ten, fixed now; ORACLE's HARD survival is matched within 0.10 by the band.
**Fallbacks (frozen):** a world failing its pilot rule after the next size up makes every primary that needs it "not
testable"; Holm then runs over the testable primaries at the same thresholds (no alpha recycled); "not testable" is
never YES.

## Secondaries
The full tables (every grown-in x tested-in pair, T2-T5 and DEG, normal and HARD: share, raw survival, energy, meals,
reflex shares, time to the first meal, places visited by 500); the worst directed pair; transferred minus native per
target; equivalence at ±0.07 (Grok) and on mean energy in HARD (margin 10% of ORACLE's energy); NO-PLAN against G in T2
and T5 (normal and HARD); **links: DEG-grown against T2- and T4-grown brains** (in DEG, T2 and T4; normal and HARD);
native share against log(places) and against links (with these worlds they move together; reported, not tested); the
scripted parent on the test lands; what the filters learn per world.

## Pilot (before brains; all results recorded; then the plan is complete)
1. The size rule on 50 fresh pilot lands per world (T2-T5 and DEG); if a world breaks it, the next size up.
2. The HARD rule on 100 pilot lands per world.
3. The path check on the pilot lands (and later on every land used).
4. The scripted parent survives at least 0.5 in each world it teaches in (T2-T5, DEG), or stop and return to the
   creator.
5. A timing run (100,000 childhood steps per world; also 8-10 jobs at once on the machine that will run them).

## Build checks (before data)
SHAPE-1's five engine checks on the new worlds (value iteration = the grid planner on T2 with straight links; backprop
against finite differences; the C++ world against the Python reference step by step, with wrap-around and king's moves;
determinism; ORACLE and RANDOM everywhere) and: resume after a simulated crash gives a finished brain; no two seeds share
a training land (all lands used). Analysis script committed before data (tested on made-up data); a blind recompute
after.

## Compute
Childhoods about 0.75 h (T2), 2.2 h (T3), 6.8 h (T4), 20 h (T5), about 1 h (DEG) each: G about 500 core-hours, NO-PLAN
about 80. Tests: 80 brains x 5 worlds x 2 conditions x 100 lives, several hours. Machines: the Uzbekistan PC after
V2-24b (about 10 jobs at once, about 3 days), Oracle's always-free 2 cores, OSPool if approved (a 5D childhood as resumed
pieces under 10 hours). Never GitHub Actions; nothing heavy on the creator's PC. If compute runs short, cut in this
order before data: NO-PLAN T5, then seeds 16 -> 12 in T2-T3 and DEG only.

## Power (checked on SHAPE-1's data before v3)
Primary 2: SHAPE-1's transfer pairs among 2D-4D had 16-brain means 0.88-0.99; simulated, 12 pairs at mean 0.80 and
spread 0.25 all pass 99% of the time; at 0.70 and 0.30, 14%. Primary 3 off the ceiling: with a spread of 0.10-0.15 in
survival, the 90% interval of a difference of two 16-brain means is about ±0.06-0.09 before land resampling: inside
±0.10 if the true difference is near 0, not if it is 0.05 or more.

## Expected (the assistant, before freezing)
Primary 1: 75%. Primary 2: 55%. Primary 3: 35% (gate and equivalence both needed). NO-PLAN clearly below G in T2 and
T5: 80%. DEG-grown brains as good as T2-grown ones in DEG: 70%.

## Named limits
Lattice "dimension" only; dimension, links and places travel together in the main worlds; DEG separates links (with
its own shape), places are not separated; one body; the oracle is a script; HARD is one kind of scarcity (slower
regrowth) and brains meet it untrained; test lands are shared by all brains (resampled in the bootstrap).
