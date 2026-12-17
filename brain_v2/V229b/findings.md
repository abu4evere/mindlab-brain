# V2-29b findings: a richer memory of what Bob ate, felt at the bite

**Answer: NO at both delays.** The richer memory works: Bob now knows the poison sharply and finds its exact delay. But
feeling that knowledge at the bite still makes him eat more of everything and die far more often. Knowing alone (no
feeling) barely changes his choices.

Plan: `questions.md` (tag `V229b-frozen`); `amendment.md`. Stage 1 (offline memory scoring): PASS. Checks before data
9/9. Runs: 136 jobs on Google (8 repro + 64 adult + 64 test), 16-17 Dec 2026, none failed. Numbers: the frozen
`analyse_v229b.py` -> `findings_numbers.md`, `analysis.json`. **Blind recompute** by a fresh subagent from the plan and
the raw data only (`recompute_v229b_blind.md`, its code and output beside it): **every number identical**, both
verdicts the same; data checks clean (128 test files, 50 lives each, the same lands in the same order, no pair excluded).

## Reuse check: PASS
V2-29's MEM and MEM-FELT brains were reused; a rerun of seeds 1-2 at both delays reproduced them byte for byte (8/8),
and every re-tested life field matched (105,600 values).

## Knowing (manipulation check): PASS
Separation (poison's hurt minus the larger of the others', at new-food bites), HAZ - MEM: **+0.410 [+0.404, +0.417]**
at delay 14, **+0.551 [+0.545, +0.557]** at delay 42, 16/16 seeds. HAZ finds the true delay in 799/800 and 800/800 lives.
At the end of lives the poison's hurt is 0.94-0.95 (MEM 0.33-0.44), the safe food's about 0.10.

## Primary: poison share of new-food bites, HAZF - HAZ (16 seeds, paired)
| delay | HAZ | HAZF | difference [95%] | p (exact sign-flip) | guards: poison/1000, survival | verdict |
|---|---|---|---|---|---|---|
| 14 | 0.448 | 0.413 | -0.034 [-0.049, -0.022] | 0.00003 (15 of 16 lower) | +2.72 [+1.79, +3.66] fail; -0.596 [-0.634, -0.560] fail | **NO** |
| 42 | 0.487 | 0.397 | -0.090 [-0.113, -0.070] | 0.00002 (16 of 16 lower) | +2.73 [+1.82, +3.58] fail; -0.758 [-0.799, -0.710] fail | **NO** |
The share falls (Holm passes at both delays), but only because HAZ-FELT eats more of everything: poison bites per 1,000
rise, safe +2.5/+3.7, ordinary +4.9/+11.0, and survival falls from 0.925 to 0.329 and from 0.920 to 0.163.

## What happened (secondaries)
- **Sharp knowing made the feeling worse, not better:** the survival interaction (HAZF - HAZ) - (FELT - MEM) is
  -0.49 at both delays. Felt cost per poison bite doubles (MEM-FELT 13-19, HAZ-FELT 31-36), and felt energy falls below
  0 in 4% of steps at delay 42.
- **Knowing alone hardly moves the choice:** HAZ - MEM poison share -0.017 [-0.026, -0.007] at 14, -0.001 [-0.007,
  +0.005] at 42; survival unchanged. Given a real chance, HAZ takes the poison 0.31 of the time and the safe food 0.35
  at delay 42, although it marks the poison as hurting at 0.95.
- **HAZ-FELT had not finished learning:** its share was still falling at 1M steps at both delays (V2-29's rule:
  unconverged). A longer adult phase might lower the share further; it does not touch the survival collapse.
- Home survival 0.98-0.99 in every arm: nothing lost at home.

## Reading (after the data, labelled as such; not tested)
1. **The memory problem is solved.** The per-colour, per-lag table discovers the delay and the poison exactly. What is
   missing is the *use* of that knowledge.
2. **Feeling a predicted cost as present hunger is the wrong channel for an item-specific harm.** It lowers felt
   energy, so the hunger drive pushes Bob to eat more, which brings more poison. Winter worked through this channel
   because winter hunger hits every plan; sickness from one food does not. (The council said the same on 16 Dec.)
3. **A guess to check before building anything:** in this world the poison may cost too little to matter. MEM already
   survives 92% of lives while eating poison 12 times per 1,000 steps; if ignoring the poison is nearly free, a brain
   that knows it has little reason to change. Checking this needs only the existing data (deaths and energy around
   poison bites), and a world where the poison costs more.

## Next (the creator decides)
The order chosen on 16 Dec assumed a "no" would be a memory failure; it is a use failure, so the tiny-learned-memory
test is not the natural next step. Candidates: (a) the cost check above, from existing data; (b) the same HAZ knowledge
in a world where poison is costlier; (c) the knowledge sent to the choice itself (a learned aversion to that colour's
bite, a three-factor rule) rather than to hunger or the map.

## Added after the data (17 Dec 2026): does the poison cost enough to matter? (exploratory, not a test)
`explore_poison_cost.py` -> `explore_poison_cost.txt`, on the existing MEM and HAZ test lives (no felt cost). The guess
in Reading 3 was **mostly wrong**: the poison is not free.
- Each poison bite is a net loss of 20; over a life the poison takes back 27-31% of the meal energy Bob gains (a net
  loss of 11-12%); skipping every poison bite would give about +220 to +240 energy per 1,000 steps.
- **Almost every death is in lives with much poison:** survival by poison-rate thirds is 0.99-1.00 / 0.97-0.99 /
  0.74-0.78; within a brain, lives that died ate +10 to +22 more poison per 1,000 steps than lives that survived.
- Caveat: this is a correlation; lives in poor food spots may die of hunger and eat more poison because of it, and a
  short life inflates its per-1,000 rate.
**New reading (not tested):** avoiding the poison would pay, but Bob's planner can only learn to weigh the hurt channel
from reward, and the loss arrives D steps after the bite, so the credit lands on whatever Bob is doing then, not on
the bite. The table knows the cause, but nothing carries that knowledge back to the value of the bite. In V2-27 the
pain came at the bite, so learning to use the hurt channel was easy. This points to option (c): use the table to route
the delayed loss back to the bite that caused it (a three-factor or eligibility rule), not into hunger or a feeling.
