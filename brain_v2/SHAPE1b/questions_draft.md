# SHAPE-1b: one brain, worlds of 2 to 5 dimensions made equally hard (DRAFT v1, not frozen)

Draft 16 Dec 2026, after SHAPE-1 (tag `SHAPE1-done`) and the creator's "design SHAPE-1b properly". Goes to the
advisers, then to the creator; frozen only on the creator's yes. Paper 2's "any dimension" evidence.

## Why
SHAPE-1 answered YES and YES: one unchanged 83-number brain lives in 2D, 3D and 4D worlds and in a dimension it did not
grow up in. But its higher worlds were smaller boxes, so they were easier: a random walker lived 84% of lives in 4D and
96% in 5D, and 5D could not be judged. More dimensions meant less distance. SHAPE-1 cannot say whether the number of
dimensions itself changes how well the brain lives.

## Question
When worlds of 2, 3, 4 and 5 dimensions are made **equally hard**, (1) does the one unchanged brain live in each,
(2) does it live in one it did not grow up in, without retraining, and (3) **is it equally good in all of them**?

## The worlds: wrap-around (tori), sized by one rule
A d-dimensional lattice whose edges wrap around (a torus): no boundary, so every place has exactly 2d links (no
"fewer links at the edge"). About 10% walls, redrawn until the open places connect; otherwise SHAPE-1's world (one
shelter; three food patches of 4 linked places that move twice per life at least 5 links away; regrowth 200; life
3,000; the same body, reflexes, meaning table).

**The size rule (fixed before any brain):** in each dimension, the smallest size from the menu at which RANDOM survival
is at most 0.10 while ORACLE survival is at least 0.90. Menu: 2D sides 14, 20, 28, 40; 3D 6, 8, 10, 13; 4D 4-7;
5D 3-6.

An exploration (`../SHAPE/explore_tori.py`, `../SHAPE/output/explore_tori.json`; 30 lands used by no study; no brain)
gives:

| world | side | places | links | RANDOM | ORACLE | distance to nearest food | mean path | diameter |
|---|---|---|---|---|---|---|---|---|
| T2 | 14 | 196 | 4 | 0.00 | 1.00 | 3.6 | 7.0 | 14 |
| T3 | 8 | 512 | 6 | 0.07 | 1.00 | 3.3 | 6.0 | 12 |
| T4 | 6 | 1,296 | 8 | 0.00 | 1.00 | 3.5 | 6.0 | 12 |
| T5 | 5 | 3,125 | 10 | 0.00 | 1.00 | 3.8 | 6.0 | 10 |

The one rule also matches what the agent meets: the distance to food (3.3-3.8) and the mean path (6-7). It does
**not** match the number of places: the 5D world has 16 times as many places as the 2D one (more to explore and
remember). That is named, not hidden: matched on what the agent faces, not on volume. The pilot re-checks the rule on 50
fresh pilot lands; if a world breaks it there, the next size up is used (recorded before any brain).

## The brain: SHAPE-1's graph-Bob, with the review's fixes
The same 83 numbers, the same plan (30 rounds of value iteration over the whole graph; every diameter here is at most
14, so 30 rounds reach everywhere), the same senses (each place's 5 channels, mean and max over its links), the same
childhood (BEST's recipe: 4M steps, parent fading by 2.4M, Y and FR replay, the kept copy by BEST's rule). Fixes from
SHAPE-1's code review (its amendment A3):
1. Training lands drawn from a seed sequence (study, world, seed, life): no two seeds ever share a land.
2. Colours dealt per land, as the plan says.
3. The move bias's minus log k uses k = the number of links (here 2d, the same at every place of a world), so the
   odds of moving against staying do not grow with the dimension; nothing remembered about walls enters it.
4. The action draw sized to the action set (no fixed 16-slot buffer).
5. A safety copy every 500,000 steps, resumed after a crash (a 5D childhood is about 20 hours).

## Arms
- **G** (graph-Bob) grown in T2, T3, T4, T5: 16 seeds each.
- **NO-PLAN** (the same brain with 0 rounds of planning) in T2 and T5: 8 seeds each (seeds 1-8, paired with G).
- **SHAPE-1's 96 brains** (grown in boxes) tested in the tori: no new childhood; does a brain grown in a box live in a
  wrap-around world? (Tested with the move rule they grew under: SHAPE-1's k, a switch in the engine.)
- Dropped from the old list, with reasons: DEEP (more rounds) is not needed (diameters at most 14 < 30 rounds);
  GRID-Bob is answered by SHAPE-1's check 1 (on a 2D lattice the graph plan equals the grid planner exactly);
  MEAN-only's reason (links differing within a world) is gone on tori.

## Tests
50 test lives per brain and world, learning off, sampled actions, on 50 fixed fresh test lands per world (the same for
every brain). Measures: survival to step 3,000 (primary), mean energy, meals per 1,000, reflex shares (steps and meals).
Brain share = (brain - RANDOM) / (ORACLE - RANDOM), not clipped; raw survival always beside it.

## Primary (three tests; Holm over the three; bootstrap over brains, 10,000 resamples, default_rng(0))
1. **Lives in 2 to 5 dimensions:** in each of T2-T5, G's mean brain share (16 native brains) has a 95% lower end above
   0.5. All four required (p = the largest of the four one-sided p's).
2. **Lives untrained in another dimension:** for each target t in T2-T5, the 48 brains grown in the other three
   (bootstrap within each source world) have a mean brain share in t with a 95% lower end above 0.5. All four required.
3. **Equally good in every dimension (new):** for each of T3, T4, T5, the native mean brain share minus T2's has a 90%
   interval inside [-0.10, +0.10] (an equivalence test: two one-sided tests at 0.05 each; p = the largest of the six).
   The margin 0.10 is fixed now: a difference of a tenth of the way from random to the script.

## Secondaries
The 4 x 4 table (share, raw survival, energy, meals, reflex shares); transferred minus native per target; NO-PLAN against
G in T2 and T5; SHAPE-1's box brains in the tori; the trend of native share across d (a line through T2-T5, slope and
interval); what the filters learn per world.

## Pilot (before brains; stopping rules)
1. The size rule on 50 pilot lands (above).
2. The scripted parent must survive at least 0.5 in each world, or stop and return to the creator.
3. A timing run (100,000 childhood steps per world on the machine that will run it) to fix the compute plan.

## Compute (from SHAPE-1's measured childhoods, scaled by places x links)
One childhood: about 0.75 h (T2), 2.2 h (T3), 6.8 h (T4), 20 h (T5); 16 seeds of each about 480 core-hours, NO-PLAN
about 80 more, tests small. Machines: the Uzbekistan PC after V2-24b (about 10 jobs at once: roughly 2-3 days), Oracle's
always-free 2 cores, OSPool if the application is approved (jobs under 10 hours: a 5D childhood runs as 2-3 resumed
pieces). Never GitHub Actions; nothing heavy on the creator's PC. If compute runs short, cut in this order before data:
SHAPE-1's box brains in tori (cheap anyway), NO-PLAN T5, then seeds 16 -> 12 in every world (the primaries keep all four
worlds).

## Power note
SHAPE-1's native shares had 95% intervals about +-0.02 to +-0.07 with 16 brains. If T2-T5 behave alike, Primary 3's
90% intervals of a difference should be about +-0.03 to +-0.08, inside +-0.10. If 5D brains spread like SHAPE-1's 4D
ones (+-0.07), equivalence is close to the edge.

## Expected (the assistant, before freezing)
Primary 1: 75%. Primary 2: 65%. Primary 3: 45% (more places to learn in 5D may cost a little). NO-PLAN clearly below G
in T2 and T5: 80% (food is now as far in 5D as in 2D). Box brains live in tori (share above 0.5): 70%.

## Named limits
Matched on distance and on a random walker's failure, not on the number of places; straight links given by the world;
one body; the oracle is a script; near the ceiling (shares close to 1), equivalence is easier to show, so raw survival,
energy and the slope are reported beside it; "dimension" is the lattice's, not a physics.
