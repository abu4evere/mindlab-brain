# V2-17 findings: hunger that remembers, fixed (12 Dec 2026)

**Plan:** `questions.md` (frozen 12 Dec 2026, tag V217-frozen; the creator: "do the fixed version first send it to
council", then "push it to cloud"), round-table `roundtable_v217_2026-12-12.md`, checks `checks_v217.log` (6/6 laptop,
5/5 quick on both clouds), frozen analysis `analyse_v217.py` (before data), amendment A1 (`amendment.md`, before the
main data: deaths outside winter computed uniformly). **Gate:** passed on all three conditions and all 4 seeds
(`output/gate/gate.md`). Runs: Oracle 40 jobs, Google 24, 0 failures. Numbers: `output/analysis.md`; **blind recompute
matches** (`recompute_v217_blind.md`).

## Answer: yes, for the first time. A Bob whose slow memory of hunger is felt, and hurts, fills up before a warned winter, because of the warning, and survives far more often.

| arm (world W; 16 seeds x 50 lives) | energy at winter onset | alive past the last winter |
|---|---|---|
| FROZEN (BEST, no learning; V2-15) | 153.8 | 0.049 |
| FREE (plain adult learning; V2-15) | 165.0 | 0.092 |
| ANTIC (V2-16's memory) | 165.0 | 0.105 |
| **ANTIC2 (the fixed memory, felt)** | **180.7** | **0.405** |
| **ANTIC2R (the fixed memory, felt and hurts)** | **182.4** | **0.436** |
| (V2-15's RULE: a written "walk to food while warned", for reference) | 180.0 | 0.474 |

1. **ANTIC2R passes all four primaries:** fill-up vs FROZEN +28.6 [+25.3, +31.5]; season signature vs its U twin
   +0.094 [+0.078, +0.111]; alive past the last winter vs FROZEN +0.387 [+0.344, +0.431]; fill-up vs plain learning
   +17.4 [+16.1, +18.8]; every seed (16 of 16) on all four. **YES.** It reaches the written rule's level (180 energy,
   0.47 survival) by learning alone.
2. **ANTIC2 (the planned primary) passes three of four:** P1 +26.9, P3 +0.356, P4 +15.7 (all 16 of 16 seeds), but **P2
   misses**: its season signature is only slightly above its U twin's (+0.012 [-0.009, +0.033]). By the frozen rule:
   **no** for ANTIC2.
3. **It is anticipation, by the probes, in both arms:** after a warning with no winter Bob fills up +27 to +28 vs
   FROZEN; before a winter with no warning only +10 to +11; difference +16.7 to +16.9, 16 of 16 seeds. (V2-15's plain
   learner: +11.5 vs +11.4, no difference.)
4. **The memory learned the warning, through time:** its weight on the slow trace of the season sense is about +93 in W
   and about -23 in U (16 of 16 seeds each); the felt hunger h is 0.21 in the last 50 autumn steps vs 0.03 in calm
   times, and 0.21 higher than in the U twin's late autumn. (At the gate, after 200k steps of the memory alone, late-autumn
   h was only 0.03 to 0.05; it grew with experience.)
5. **Felt-only vs felt-and-hurts:** ANTIC2R - ANTIC2 is small and not clear on fill-up (+1.7 [-0.1, +3.4]) or survival
   (+0.031 [-0.016, +0.076]). The difference shows in *how*: when hunger only steers, Bob's extra meals in autumn are
   not concentrated in autumn enough to pass P2, and ANTIC2's fill-up slipped after 500k steps (1M - 750k -2.4
   [-3.7, -1.0]); when it also hurts, autumn eating is clearly concentrated (P2) and stays stable to 1M (+0.4).
6. **Cost (the no-loss gate fails vs FROZEN on one test):** survival at home with reflexes off (A5s) -0.095 (ANTIC2) and
   -0.098 (ANTIC2R) vs FROZEN; home with reflexes on (-0.007, -0.001) and detours (R2, 1.0) are kept. Against plain
   learning (V2-15's FREE, which lost more), both are better at home (+0.05) and on A5s (+0.04).
7. **Deaths outside winter** (amendment A1) rose by +0.31 / +0.37 of lives, but this is **not** a sign of fear: the
   memory Bobs live about 580 steps longer than plain learners (ANTIC2 +582 [+510, +657]; ANTIC2R +577 [+491, +673]),
   so more of them survive winters and die later, outside winter. Unlike V2-16's fear question, no over-caution is shown.
8. **Predictions:** gate 50% (passed); ANTIC2 YES 15% (no, narrowly on P2); ANTIC2R YES 30% (yes); ANTIC2R fills up
   more than ANTIC2 55% (not shown).

## What it means
- **The wall moved.** For two studies Bob learned only "eat a bit more". With a slow memory of his own hunger that
  counts death as the worst hunger, has a sense of time, and is felt as hunger now, he learned that the warning means
  winter, and acted on it. V2-16's failure was a build fault, as its findings said.
- **The creator's idea held:** "there should be reason to eat and this would be pain." The version where the predicted
  hunger also hurts is the one that passes everything and stays stable. Cradle's C2-P (pain teaches) points the same way.
- **This is what the literature calls allostasis** (Sterling 2012): regulation by predicting need. The memory is
  built in (the coupling "expected extra hunger is felt and hurts"); what it predicts, and when, Bob learned.

## Limits
One body and world family; 1M adult steps; FROZEN, FREE and ANTIC reused from V2-15/V2-16 (same lands and seeds; the
same machine families); the memory's input is Bob's body levels and their slow traces only (the warning reaches it
because the season sense is one of them); trace time constant (100 steps), gs 0.995 and the baseline are chosen, not
anchored; the felt-and-hurts coupling is built in and labelled; A5s loss vs FROZEN. Not yet shown: whether it holds in
a harsher or different world, with no warning sense at all (a learned clock), or in ACL.
