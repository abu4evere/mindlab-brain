# LV1 findings: predictions of Levin's framework, tested in Bob (4 Dec 2026)

Plan: `questions.md` (tag LV1-frozen, the creator's sign-off; amendment A1 before data: the break is local to one cell).
Analysis: the frozen `analyse_lv1.py` (committed before data); numbers from `output/analysis.md`. Runs: the second PC
(Windows, Ryzen 5 5600, Python 3.14.10, numpy 2.5.3), 96 jobs (6 agents x 16 seeds), 0 failures, every test complete.
Blind recompute: `recompute_lv1_blind.md` (see the end). What this cannot test is stated in the plan: the "Platonic space"
itself; the results below are about the framework's behavioural predictions, in a system where every rule is known.

## The table (planner column = the brain alone, reflexes off; means over 16 seeds)
| agent | what we put in | BROKEN (silent local failure) | its sham | undisturbed | BLOCK (visible wall) | R2 detour | survival |
|---|---|---|---|---|---|---|---|
| BEST | body, planner, 4M-step childhood | **0.311** | 0.902 | 0.980 | **0.943** | **1.000** | 0.824 |
| BEST-NOPLAN | BEST's weights, 1 planning round | 0.012 | 0.030 | 0.027 | 0.025 | 0.010 | 0.000 |
| NAIVE | body, planner, random weights | 0.031 | 0.048 | 0.047 | 0.040 | 0.010 | 0.000 |
| NAIVE-NOPLAN | random weights, 1 round | 0.005 | 0.016 | 0.013 | 0.027 | 0.002 | 0.000 |
| RAND | body, random moves | 0.012 | 0.018 | 0.015 | 0.015 | 0.000 | 0.000 |
| SCRIPT | written rules for every move | 0.180 | 0.920 | 0.980 | 1.000 | 1.000 | 0.940 |

## Readings
1. **Prediction 1 (workarounds nobody programmed): partly.** BEST gets around a silent broken move far more often than
   random moves (BEST − RAND **+0.299 [+0.277, +0.323]**, 16/16 seeds) and more often than the written-rule forager
   (0.311 vs 0.180), with no rule anywhere about broken moves. But the break costs it most of its success (disturbed −
   sham −0.591 [−0.611, −0.569]): it keeps trying the broken direction (on average **10.8 attempts per walk**; the
   policy gives that direction probability 0.75 at the break) and gets through by eventually sampling a side step.
   Against a visible wall (BLOCK) it replans almost perfectly (0.943; BEST − RAND +0.928).
2. **The delayed-gratification signature: not seen.** After the first failed attempt, moving away from the food and
   then reaching it happened in 0.3% of BEST's walks, the same as random moves (BEST − RAND +0.001 [−0.006, +0.006]).
   Bob does not "de-sort" around the broken spot the way Levin's sorting algorithms did; he persists until a random
   side step works.
3. **Prediction 2 (competence before training): essentially not.** The untrained brain (NAIVE) is close to random moves
   everywhere: tiny but above-zero edges on BLOCK (+0.025 [+0.004, +0.049]) and R2 (+0.010 [+0.003, +0.019]), none on
   BROKEN (+0.019 [−0.003, +0.044]) or survival. The planning loop adds a sliver for random weights (NAIVE − NAIVE-NOPLAN
   on BROKEN +0.026 [+0.005, +0.050]).
4. **Where the competence lives: training plus the planning loop.** With BEST's trained weights but one planning round,
   everything collapses to random level (BEST − BEST-NOPLAN: BROKEN +0.300, BLOCK +0.918, R2 +0.990, all 16/16; caveat
   from the council: BEST-NOPLAN runs out of its training regime).
5. **The body column measures the written hunger reflex, not the brain.** With reflexes on, every agent scores the
   same (BROKEN 0.180, sham 0.920), because the walks start hungry and the hunger reflex takes over and walks the
   shortest path. The written reflex has no workaround for a silent break: it fails as often as SCRIPT does. That is
   itself a clean result: **hand-written rules are the most brittle part of Bob**; the learned planner is the part that
   finds its way around (0.311 vs 0.180).

## What to tell Levin (proposed wording, for the creator)
"In a fully specified 236-weight agent, a learned planner recovered from a silent, local motor failure far more often
than random action or our written-rule controls, without any rule or training about such failures. But it did so by
persistence plus chance side-steps, not by the temporary move-away-then-around pattern your sorting algorithms showed;
and the same architecture with untrained weights showed almost no competence. In this system the competence came from
training plus the planning structure we built. These results are consistent with the framework's prediction of
unprogrammed recovery in a minimal system, and do not show its delayed-gratification signature or competence before
training. They cannot speak to the Platonic-space explanation itself."

## Limits
One architecture, one world; frozen brains (no online learning during the walk); the body state is held fixed during
a walk; walks start hungry, so the reflex column says nothing about the brain; one PC (Windows); eligible cases differ slightly by agent (43-50 per seed), see the recompute.

## Blind recompute
`recompute_lv1_blind.md`: a fresh agent that never saw `analyse_lv1.py` or its outputs recomputed from the 96 raw files
(all present, no malformed entries, one machine). **Every number and reading agrees** (BEST − RAND BROKEN +0.2990
[+0.2776, +0.3231]; NAIVE − RAND BROKEN +0.0187 [−0.0027, +0.0446]; signature BEST − RAND +0.0006 [−0.0062, +0.0069];
the body column identical for every agent). Its one note, added to the limits: in the planner column the number of
eligible BROKEN and BLOCK cases varies a little by agent (43-50 per seed for NAIVE, the NOPLANs and RAND; 50 for BEST),
because a case is kept only when a direction could be broken where that agent actually stood at step 3; so the paired
differences compare slightly different sets of lands. Findings final.

## Addendum (post-hoc check, 2026-12-04 23:28 EST; after the findings, decides nothing frozen; `posthoc_alt_routes.py`)
Before writing to Levin, the creator asked for a double check. One claim needed it: "no move away" only means something
if a move away was needed. At each break cell (planner column, cases replayed to step 3, all matched to the logged break):
- **Another shortest direction existed** (no detour needed): BEST 323 of 800 cases, success **0.610**; RAND 436 of 738,
  success 0.021.
- **Every shortest route needed the broken direction** (Bob had to leave the shortest route): BEST 477 cases, success
  **0.109**, 13.4 attempts per walk; RAND 302 cases, success **0.000**.
- Among BEST's 52 successes of the second kind, only 2 show the distance to food strictly rising (the frozen
  signature); the rest got around by a **sideways step that kept the distance the same**, not by moving farther away.
So the corrected reading: when a detour was required, BEST still got around 11% of the time (random moves never did),
mostly by sideways steps at equal distance; the strict "move farther away, then succeed" pattern was almost absent
(2 of 800 walks). Also a wording correction: BEST was never trained on **silent** failures, but in childhood its moves
did fail at visible walls (its bump lessons), so "no training about failed moves at all" would be too strong.
